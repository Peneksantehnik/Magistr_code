using System;
public static class LaneMath
{
    // Attach movement and grounded checks separately in the actual Unity scene.
    public static int Shift(int lane, int direction)
    {
        if(lane < -1 || lane > 1 || direction < -1 || direction > 1)
            throw new ArgumentOutOfRangeException();
        return Math.Max(-1, Math.Min(1, lane + direction));
    }
    public static int WorldX(int lane) { return 2 * Shift(lane, 0); }
}
