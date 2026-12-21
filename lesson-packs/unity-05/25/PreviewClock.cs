using System;
namespace Magistr.UnityL25
{
    // A museum display queues a postcard preview; no collision, proximity, player effect or combat.
    public enum DisplayPhase { Ready, Waiting, Resting }
    public sealed class PreviewClock
    {
        private readonly double delay, rest;
        private double left;
        public DisplayPhase Phase { get; private set; }
        public int Previews { get; private set; }
        public double Remaining { get { return left; } }
        public PreviewClock(double preparation, double restSeconds = 1)
        {
            if (!(preparation > 0) || !(restSeconds > 0) || double.IsInfinity(preparation) || double.IsInfinity(restSeconds))
                throw new ArgumentOutOfRangeException();
            delay=preparation;rest=restSeconds;
        }
        public bool Book()
        {
            if(Phase!=DisplayPhase.Ready) return false;
            Phase=DisplayPhase.Waiting;left=delay;return true;
        }
        public bool Cancel()
        {
            if(Phase!=DisplayPhase.Waiting) return false;
            Phase=DisplayPhase.Ready;left=0;return true;
        }
        public bool Advance(double seconds)
        {
            if(Phase==DisplayPhase.Ready || !(seconds>0) || double.IsInfinity(seconds))return false;
            bool preview=false;
            if(Phase==DisplayPhase.Waiting && seconds+1e-8>=left)
            {
                seconds=Math.Max(0,seconds-left);
                Phase=DisplayPhase.Resting;left=rest;Previews++;preview=true;
            }
            left=Math.Max(0,left-seconds);
            if(Phase==DisplayPhase.Resting && left<=1e-8){Phase=DisplayPhase.Ready;left=0;}
            return preview;
        }
    }
}
