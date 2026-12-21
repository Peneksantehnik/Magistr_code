using System;
namespace Magistr.UnityL21
{
    public enum LandingState { Idle, Run, Air }
    public static class LandingStateRules
    {
        public const float DefaultDeadZone = 0.05f;
        public static float FilteredSpeed(float raw, float deadZone = DefaultDeadZone)
        {
            float speed = Math.Abs(raw);
            return speed <= Math.Max(0, deadZone) ? 0f : speed;
        }
        public static LandingState Classify(float raw, bool grounded, float deadZone = DefaultDeadZone)
        {
            if (!grounded) return LandingState.Air;
            return FilteredSpeed(raw, deadZone) == 0 ? LandingState.Idle : LandingState.Run;
        }
    }
}
