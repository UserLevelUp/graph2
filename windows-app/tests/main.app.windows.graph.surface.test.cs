using System;
using System.Drawing;

namespace Graphics
{
    internal static class GraphSurfaceTests
    {
        private static Color Pixel(GraphSurface surface, int x, int y, int width, int height)
        {
            using var image = new Bitmap(width, height);
            using (var drawing = System.Drawing.Graphics.FromImage(image))
                surface.Draw(drawing);
            return image.GetPixel(x, y);
        }

        internal static void Run()
        {
            using var surface = new GraphSurface();
            surface.EnsureSize(4, 4, Color.White);
            Color first = Color.FromArgb(17, 139, 231);
            surface.Plot(new Point(1, 1), first);
            foreach (Point point in new[] { new Point(1, 1), new Point(2, 1), new Point(1, 2), new Point(2, 2) })
                SlopeColorTests.Check(Pixel(surface, point.X, point.Y, 4, 4).ToArgb() == first.ToArgb(),
                    "Each pixel of a plotted dot retains its color.");
            SlopeColorTests.Check(Pixel(surface, 0, 0, 4, 4).ToArgb() == Color.White.ToArgb(),
                "Plotting leaves other pixels unchanged.");

            Color replacement = Color.FromArgb(245, 120, 9);
            surface.Plot(new Point(1, 1), replacement);
            SlopeColorTests.Check(Pixel(surface, 1, 1, 4, 4).ToArgb() == replacement.ToArgb(),
                "A later sample replaces the color at the same pixel.");
            surface.Plot(new Point(1, 1), first);

            surface.EnsureSize(8, 8, Color.White);
            SlopeColorTests.Check(Pixel(surface, 1, 1, 8, 8).ToArgb() == first.ToArgb(),
                "Growing the surface preserves existing colors.");
            Color second = Color.FromArgb(202, 44, 99);
            surface.Plot(new Point(6, 6), second);
            surface.EnsureSize(2, 2, Color.White);
            surface.EnsureSize(8, 8, Color.White);
            SlopeColorTests.Check(Pixel(surface, 6, 6, 8, 8).ToArgb() == second.ToArgb(),
                "Shrinking and expanding preserves off-screen colors.");

            surface.Clear(Color.White);
            SlopeColorTests.Check(Pixel(surface, 1, 1, 8, 8).ToArgb() == Color.White.ToArgb()
                && Pixel(surface, 6, 6, 8, 8).ToArgb() == Color.White.ToArgb(), "Clear removes plotted colors.");
            SlopeColorTests.Throws<ArgumentOutOfRangeException>(() => surface.EnsureSize(0, 4, Color.White),
                "Invalid surface dimensions are rejected.");

            var disposed = new GraphSurface();
            disposed.Dispose();
            SlopeColorTests.Throws<ObjectDisposedException>(() => disposed.EnsureSize(4, 4, Color.White),
                "A disposed surface cannot be reused.");
        }
    }
}
