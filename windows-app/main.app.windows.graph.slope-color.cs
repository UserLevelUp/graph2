using System;
using System.Drawing;

namespace Graphics
{
    internal static class SlopeColor
    {
        internal static Color? FromScreenTangent(double dx, double dy)
        {
            if (!double.IsFinite(dx)) throw new ArgumentOutOfRangeException(nameof(dx));
            if (!double.IsFinite(dy)) throw new ArgumentOutOfRangeException(nameof(dy));
            if (dx == 0 && dy == 0) return null;

            // Screen Y points down; a slope is an unoriented line, so fold by pi.
            double angle = Math.Atan2(-dy, dx);
            if (angle < 0) angle += Math.PI;
            if (angle >= Math.PI) angle -= Math.PI;
            return FromHue(angle / Math.PI * 360.0);
        }

        private static Color FromHue(double hue)
        {
            double h = ((hue % 360.0) + 360.0) % 360.0 / 60.0;
            double x = 1.0 - Math.Abs(h % 2.0 - 1.0);
            (double r, double g, double b) = (int)h switch
            {
                0 => (1.0, x, 0.0),
                1 => (x, 1.0, 0.0),
                2 => (0.0, 1.0, x),
                3 => (0.0, x, 1.0),
                4 => (x, 0.0, 1.0),
                _ => (1.0, 0.0, x),
            };
            return Color.FromArgb((int)Math.Round(r * 255), (int)Math.Round(g * 255), (int)Math.Round(b * 255));
        }
    }
}
