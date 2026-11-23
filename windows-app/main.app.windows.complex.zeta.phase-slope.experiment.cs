using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Numerics;
using System.Text;
using System.Threading.Tasks;

namespace Graphics
{
    // defines: graph.complex.phase_slope.model
    // Compares three colorings of zeta over one window: the original four sign quadrants,
    // continuous phase arg(zeta), and the slope color of isophase lines (level curves of arg zeta).
    internal static class ComplexPhaseSlope
    {
        internal const double MinSigma = -0.5, MaxSigma = 1.5, MinT = 12, MaxT = 26;
        internal const int PanelWidth = 200, PanelHeight = 560;
        internal static readonly double[] Zeros = { 14.134725141734694, 21.022039638771555, 25.010857580145689 };
        internal static readonly Complex[] Controls = { new(0.5, 18), new(1.2, 14.134725141734694) };
        private static readonly Color[] Quadrants =
            { Color.DeepSkyBlue, Color.DeepPink, Color.Gold, Color.Green };

        internal static double SigmaPerPixel => (MaxSigma - MinSigma) / PanelWidth;
        internal static double TPerPixel => (MaxT - MinT) / PanelHeight;

        internal static Color? ColorForSlope(double slope) =>
            SlopeColor.FromScreenTangent(1 / SigmaPerPixel, -slope / TPerPixel);

        // Isophase tangent in (sigma, t) is conj(zeta'/zeta); convert to screen pixels (Y down).
        internal static Color? IsophaseColor(Complex s)
        {
            Complex w = ZetaSwitchExperiment.Derivative(s) / ZetaSwitchExperiment.Evaluate(s);
            if (!double.IsFinite(w.Real) || !double.IsFinite(w.Imaginary)) return null;
            return SlopeColor.FromScreenTangent(w.Real / SigmaPerPixel, w.Imaginary / TPerPixel);
        }

        internal static Color PhaseColor(Complex value)
        {
            double hue = (value.Phase / (2 * Math.PI) + 1) % 1;
            return SlopeColor.FromScreenTangent(Math.Cos(hue * Math.PI), -Math.Sin(hue * Math.PI)) ?? Color.Gray;
        }

        internal static Color QuadrantColor(Complex value) =>
            Quadrants[value.Real >= 0 ? (value.Imaginary >= 0 ? 0 : 3) : (value.Imaginary >= 0 ? 1 : 2)];

        // Turns of arg(zeta) and of the folded isophase direction around a circle.
        // A simple zero gives 1 phase turn and 2 slope-hue turns. A control contour
        // avoiding zeros of both zeta and zeta' has zero turns in each.
        internal static (double PhaseTurns, double SlopeTurns) Winding(Complex center, double radius, int samples = 256)
        {
            double phase = 0, slope = 0, lastPhase = 0, lastSlope = 0;
            for (int i = 0; i <= samples; i++)
            {
                var s = center + Complex.FromPolarCoordinates(radius, 2 * Math.PI * i / samples);
                Complex value = ZetaSwitchExperiment.Evaluate(s);
                Complex tangent = Complex.Conjugate(ZetaSwitchExperiment.Derivative(s) / value);
                double p = value.Phase, d = (tangent * tangent).Phase;
                if (i > 0) { phase += Unwrap(p - lastPhase); slope += Unwrap(d - lastSlope); }
                lastPhase = p; lastSlope = d;
            }
            return (phase / (2 * Math.PI), slope / (2 * Math.PI));
        }

        private static double Unwrap(double delta) =>
            delta > Math.PI ? delta - 2 * Math.PI : delta < -Math.PI ? delta + 2 * Math.PI : delta;

        private static Complex Input(int x, int y) =>
            new(MinSigma + (x + 0.5) * SigmaPerPixel, MaxT - (y + 0.5) * TPerPixel);

        // defines: graph.complex.phase_slope.render
        internal static Bitmap Render(out string report)
        {
            const int gap = 30, left = 42, top = 70;
            var quadrant = new Bitmap(PanelWidth, PanelHeight);
            var phase = new Bitmap(PanelWidth, PanelHeight);
            var slope = new Bitmap(PanelWidth, PanelHeight);
            var pixels = new (Color Q, Color P, Color S)[PanelWidth * PanelHeight];
            Parallel.For(0, PanelHeight, y =>
            {
                for (int x = 0; x < PanelWidth; x++)
                {
                    var s = Input(x, y);
                    Complex value = ZetaSwitchExperiment.Evaluate(s);
                    pixels[y * PanelWidth + x] = (QuadrantColor(value), PhaseColor(value), IsophaseColor(s) ?? Color.Black);
                }
            });
            for (int y = 0; y < PanelHeight; y++)
                for (int x = 0; x < PanelWidth; x++)
                {
                    var c = pixels[y * PanelWidth + x];
                    quadrant.SetPixel(x, y, c.Q); phase.SetPixel(x, y, c.P); slope.SetPixel(x, y, c.S);
                }

            var result = new Bitmap(left * 2 + PanelWidth * 3 + gap * 2 + 260, top + PanelHeight + 64);
            using var g = System.Drawing.Graphics.FromImage(result);
            g.Clear(Color.FromArgb(18, 18, 24));
            using var bold = new Font("Segoe UI", 13, FontStyle.Bold, GraphicsUnit.Pixel);
            using var font = new Font("Segoe UI", 12, GraphicsUnit.Pixel);
            using var text = new SolidBrush(Color.Gainsboro);
            g.DrawString("Complex zeta coloring: original quadrants vs phase vs isophase slope", bold, text, left, 12);
            g.DrawString($"Same window; circles mark known zeros, squares mark controls. Dashed: Re(s)=½.",
                font, text, left, 34);
            string[] titles = { "Original four sign quadrants", "Phase arg ζ (hue)", "Isophase slope color" };
            Bitmap[] panels = { quadrant, phase, slope };
            using var dash = new Pen(Color.White) { DashStyle = System.Drawing.Drawing2D.DashStyle.Dash };
            for (int i = 0; i < 3; i++)
            {
                int x0 = left + i * (PanelWidth + gap);
                g.DrawImage(panels[i], x0, top);
                g.DrawString(titles[i], font, text, x0, top - 18);
                foreach (double sigma in new[] { MinSigma, 0.5, MaxSigma })
                {
                    float x = x0 + (float)((sigma - MinSigma) / SigmaPerPixel);
                    g.DrawString(sigma.ToString("0.0", CultureInfo.InvariantCulture), font, text, x - 10, top + PanelHeight + 5);
                }
                float half = x0 + (float)((0.5 - MinSigma) / SigmaPerPixel);
                g.DrawLine(dash, half, top, half, top + PanelHeight);
                PointF Map(Complex s) => new(x0 + (float)((s.Real - MinSigma) / SigmaPerPixel), top + (float)((MaxT - s.Imaginary) / TPerPixel));
                foreach (double t in Zeros) { var p = Map(new Complex(0.5, t)); g.DrawEllipse(Pens.White, p.X - 6, p.Y - 6, 12, 12); }
                foreach (var c in Controls) { var p = Map(c); g.DrawRectangle(Pens.White, p.X - 5, p.Y - 5, 10, 10); }
                panels[i].Dispose();
            }
            foreach (double t in new[] { 12.0, 14.0, 18.0, 22.0, 26.0 })
            {
                float y = top + (float)((MaxT - t) / TPerPixel);
                g.DrawString(t.ToString("0", CultureInfo.InvariantCulture), font, text, 12, y - 6);
            }
            g.DrawString("Im(s)", font, text, 3, top - 18);
            g.DrawString("Re(s)", font, text, left + PanelWidth + gap + 75, top + PanelHeight + 26);

            var sb = new StringBuilder();
            sb.AppendLine("Complex zeta phase/slope comparison (numerical; not an RH proof)");
            sb.AppendLine("point\tphase turns\tslope-hue turns");
            void Row(string name, Complex s)
            {
                var (p, d) = Winding(s, 0.25);
                sb.AppendLine($"{name}\t{p.ToString("0.000", CultureInfo.InvariantCulture)}\t{d.ToString("0.000", CultureInfo.InvariantCulture)}");
            }
            foreach (double t in Zeros) Row($"zero ½+{t.ToString("0.000", CultureInfo.InvariantCulture)}i", new Complex(0.5, t));
            foreach (var c in Controls) Row($"control {c.Real.ToString(CultureInfo.InvariantCulture)}+{c.Imaginary.ToString("0.000", CultureInfo.InvariantCulture)}i", c);
            sb.AppendLine("Radius 0.25, 256 samples. Simple zero: 1 phase turn, 2 slope-hue turns (direction folded mod π).");
            sb.AppendLine("Slope references are for dt/dσ on these axes; colors depend on the displayed aspect ratio.");
            foreach (var (name, value) in new[] { ("+π", Math.PI), ("−π", -Math.PI) })
            {
                var c = ColorForSlope(value).Value;
                sb.AppendLine($"{name} slope color: #{c.R:X2}{c.G:X2}{c.B:X2}");
            }
            report = sb.ToString();

            float lx = left + 3 * (PanelWidth + gap), ly = top;
            foreach (string line in report.Split('\n').Take(9))
            {
                g.DrawString(line.TrimEnd().Replace("\t", "   "), font, text, new RectangleF(lx, ly, 250, 60));
                ly += line.Length > 40 ? 48 : 20;
            }
            ly += 16;
            g.DrawString("Isophase slope references", font, text, lx, ly);
            ly += 22;
            foreach (var (name, value) in new[] { ("+π", Math.PI), ("−π", -Math.PI) })
            {
                var c = ColorForSlope(value).Value;
                using var brush = new SolidBrush(c);
                g.FillRectangle(brush, lx, ly + 3, 24, 12);
                g.DrawString($"{name}: #{c.R:X2}{c.G:X2}{c.B:X2}", font, text, lx + 30, ly);
                ly += 20;
            }
            g.DrawString("dt/dσ; colors depend on\nthese axes' aspect ratio.", font, text, lx, ly + 5);
            return result;
        }

        // produces: graph.complex.phase_slope.export
        internal static void Export(string pngPath)
        {
            string path = Path.GetFullPath(pngPath);
            Directory.CreateDirectory(Path.GetDirectoryName(path));
            using var image = Render(out string report);
            image.Save(path, ImageFormat.Png);
            File.WriteAllText(Path.ChangeExtension(path, ".txt"), report);
        }
    }
}
