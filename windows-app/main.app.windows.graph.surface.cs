using System;
using System.Drawing;

namespace Graphics
{
    internal sealed class GraphSurface : IDisposable
    {
        private Bitmap image;
        private bool disposed;

        internal void EnsureSize(int width, int height, Color background)
        {
            ThrowIfDisposed();
            if (width <= 0) throw new ArgumentOutOfRangeException(nameof(width));
            if (height <= 0) throw new ArgumentOutOfRangeException(nameof(height));
            if (image != null && image.Width >= width && image.Height >= height) return;

            var resized = new Bitmap(Math.Max(width, image?.Width ?? 0), Math.Max(height, image?.Height ?? 0));
            try
            {
                using (var drawing = System.Drawing.Graphics.FromImage(resized))
                {
                    drawing.Clear(background);
                    if (image != null) drawing.DrawImageUnscaled(image, 0, 0);
                }
                var previous = image;
                image = resized;
                resized = null;
                previous?.Dispose();
            }
            finally
            {
                resized?.Dispose();
            }
        }

        internal void Plot(Point point, Color color)
        {
            ThrowIfDisposed();
            if (image == null) throw new InvalidOperationException("The graph surface has no size.");
            using var drawing = System.Drawing.Graphics.FromImage(image);
            using var brush = new SolidBrush(color);
            drawing.FillRectangle(brush, point.X, point.Y, 2, 2);
        }

        internal void Clear(Color background)
        {
            ThrowIfDisposed();
            if (image == null) return;
            using var drawing = System.Drawing.Graphics.FromImage(image);
            drawing.Clear(background);
        }

        internal void Draw(System.Drawing.Graphics drawing)
        {
            ThrowIfDisposed();
            if (image != null) drawing.DrawImageUnscaled(image, 0, 0);
        }

        public void Dispose()
        {
            if (disposed) return;
            image?.Dispose();
            image = null;
            disposed = true;
        }

        private void ThrowIfDisposed()
        {
            if (disposed) throw new ObjectDisposedException(nameof(GraphSurface));
        }
    }
}
