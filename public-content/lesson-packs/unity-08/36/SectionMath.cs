using System;
public static class SectionMath
{
    public const int Length = 10;
    public static int Start(int index)
    {
        if(index < 0) throw new ArgumentOutOfRangeException(nameof(index));
        return checked(index * Length);
    }
    public static bool CanRetire(int sectionIndex, double playerZ)
    {
        // Keep the entire section immediately behind the player as a margin.
        return playerZ >= (double)Start(sectionIndex) + 2 * Length;
    }
}
