using System;
namespace Magistr.UnityL26
{
    public static class ParallaxFrame
    {
        public static double WorldOffset(double cameraDelta,double ratio) { return cameraDelta*ratio; }
        // Tile width is defined in world units. The first tile always covers the window's left edge.
        public static (double firstLeft, int count) Cover(double left,double viewWidth,double artLeft,double width)
        {
            if (!(viewWidth>0) || !(width>0) || double.IsInfinity(width) || double.IsInfinity(viewWidth) || !Finite(left) || !Finite(artLeft))
                throw new ArgumentOutOfRangeException();
            double first=artLeft+Math.Floor((left-artLeft)/width)*width;
            double total=(left+viewWidth-first)/width;
            if(total>1000)throw new ArgumentOutOfRangeException(nameof(viewWidth));
            return (first,Math.Max(1,(int)Math.Ceiling(total-1e-9)));
        }
        private static bool Finite(double x){return !double.IsNaN(x)&&!double.IsInfinity(x);}
    }
}
