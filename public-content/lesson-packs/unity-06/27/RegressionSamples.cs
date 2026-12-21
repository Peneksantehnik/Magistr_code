using System;
using System.Collections.Generic;
namespace Magistr.UnityL27
{
    // Deliberately small training fixture, not a diagnosis of the school project.
    public static class RegressionSamples
    {
        public static bool HangingWhenReleased(bool repaired,bool touchingSide,bool released)
        {
            return touchingSide && (!repaired || !released);
        }
        public static int[] TraceScore(bool repaired)
        {
            int score=0;var stages=new List<int>{score};
            foreach(char stop in new[]{'B','C','D','E'})
            {
                if(stop=='B'||stop=='D')score++;
                if(stop=='C'&&!repaired)score=0;
                stages.Add(score);
            }
            return stages.ToArray();
        }
        public static (double Y,double VerticalSpeed) Respawn(bool repaired,double landingY,double fallingSpeed)
        {
            return (landingY,repaired?0.0:fallingSpeed);
        }
    }
}
