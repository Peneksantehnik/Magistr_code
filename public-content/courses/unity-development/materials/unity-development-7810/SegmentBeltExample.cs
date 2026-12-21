using System;

namespace Magistr.SegmentBelt
{
    public static class SegmentBeltExample
    {
        public static bool TryTake(string[]? segments, ref int cursor, out string current)
        {
            if (segments == null || segments.Length == 0)
            {
                cursor = 0;
                current = string.Empty;
                return false;
            }
            if (cursor < 0 || cursor >= segments.Length)
                cursor = 0;
            current = segments[cursor];
            cursor++;
            if (cursor == segments.Length)
                cursor = 0;
            return true;
        }
    }
}
