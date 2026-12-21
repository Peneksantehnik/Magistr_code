public static class RootMotionSample
{
    // Pure arithmetic for the lesson; not an Animator or Collider controller.
    public const float Speed = 8f;
    public static float Advance(float seconds) => Speed * seconds;
}
