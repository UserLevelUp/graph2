using System;
using System.Drawing;

namespace Graphics
{
    /// <summary>
    /// Colors a plotted point by the slope of the segment that reached it.
    /// The segment angle (folded into [0, 180) degrees, so direction of travel is ignored)
    /// maps directly to hue: flat = red, rising 45 = yellow-green, vertical = cyan, falling 45 = violet.
    /// </summary>
    internal static class SlopeColor
    {
        public static Color FromSegment(Point from, Point to)
        {
            // Screen Y grows downward; negate it so a rising graph has a positive slope.
            double angle = Math.Atan2(-(to.Y - from.Y), to.X - from.X);
            if (angle < 0) angle += Math.PI;
            if (angle >= Math.PI) angle -= Math.PI;
            return FromHue(angle / Math.PI * 360.0);
        }

        public static Color FromHue(double hue)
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
