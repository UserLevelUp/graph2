using System;

namespace Graphics
{
    internal static class DemoGraph
    {
        internal static (double X, double Y, double TangentX, double TangentY) Sample(double t, double zoom)
        {
            if (!double.IsFinite(t)) throw new ArgumentOutOfRangeException(nameof(t));
            if (!double.IsFinite(zoom)) throw new ArgumentOutOfRangeException(nameof(zoom));

            double scale = zoom * t;
            if (!double.IsFinite(scale))
                throw new ArithmeticException("The graph calculation overflowed. Reduce the zoom.");

            double sin = Math.Sin(t);
            double cos = Math.Cos(t);
            double x = SignedSqrt(scale * cos) * 42;
            double y = SignedSqrt(scale * sin) * 42;

            if (zoom == 0) return (x, y, 0, 0);
            if (t == 0) return (x, y, 1, 0);
            if (scale == 0) return (x, y, 0, 0);

            // Cross-multiplied derivatives also give the limiting line at component zeros.
            double tangentX = (cos - t * sin) * Math.Sqrt(Math.Abs(sin));
            double tangentY = (sin + t * cos) * Math.Sqrt(Math.Abs(cos));
            if (!double.IsFinite(tangentX) || !double.IsFinite(tangentY))
                throw new ArithmeticException("The graph tangent overflowed. Reduce the zoom.");
            return (x, y, tangentX, tangentY);
        }

        private static double SignedSqrt(double value) =>
            Math.CopySign(Math.Sqrt(Math.Abs(value)), value);
    }
}
