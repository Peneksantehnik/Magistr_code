using System;
namespace Magistr.UnityL23
{
    // Classroom platformer only: two fixed room marks, no sensing or pursuit.
    public sealed class PatrolClock
    {
        private readonly double a, b, speed, pause, cycle;
        public double X { get; private set; }
        public bool ToB { get; private set; }
        public double WaitLeft { get; private set; }
        public double FullCycle { get { return cycle; } }
        public PatrolClock(double a, double b, double x, double speed, double pause)
        {
            if (!Valid(a) || !Valid(b) || !Valid(x) || !Valid(speed) || !Valid(pause) ||
                Math.Abs(a-b) < 0.00001 || speed <= 0 || pause < 0)
                throw new ArgumentException("Укажите две разные метки, положительную скорость и паузу не ниже нуля.");
            this.a=a;this.b=b;this.speed=speed;this.pause=pause;
            X=Math.Max(Math.Min(a,b),Math.Min(Math.Max(a,b),x));ToB=true;
            if (Math.Abs(X-b)<1e-8) ToB=false;
            cycle=2*(Math.Abs(b-a)/speed+pause);
        }
        private static bool Valid(double n) { return !double.IsNaN(n) && !double.IsInfinity(n); }
        public void Advance(double time)
        {
            if (!Valid(time) || time <= 0) return;
            // Each full cycle repeats the same phase even when the sprite starts mid-route.
            time %= cycle;
            const double epsilon=1e-8;
            while (time>epsilon)
            {
                if (WaitLeft>0)
                {
                    double part=Math.Min(WaitLeft,time);
                    WaitLeft-=part;time-=part;
                    if (time<=epsilon) break;
                }
                double goal=ToB?b:a;
                double travel=Math.Abs(goal-X)/speed;
                if (time+epsilon<travel)
                {
                    X+=Math.Sign(goal-X)*speed*time;
                    break;
                }
                X=goal;time=Math.Max(0,time-travel);
                ToB=!ToB;WaitLeft=pause;
            }
        }
    }
}
