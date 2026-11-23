using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;

namespace Graphics
{
    // Zero-density exponents E(sigma) in N(sigma, T) <= T^(E(sigma) + o(1)), the count of zeta zeros
    // with real part >= sigma and height <= T. These are published bounds, not a proof of RH.
    internal static class ZetaZeroDensity
    {
        internal sealed record Bound(string Name, string Formula, Func<double, double> Exponent, Func<double, double> Slope);

        internal static readonly Bound Ingham = new("Ingham 1940", "3(1-σ)/(2-σ)",
            s => 3 * (1 - s) / (2 - s), s => -3 / ((2 - s) * (2 - s)));
        internal static readonly Bound Huxley = new("Huxley 1972", "12(1-σ)/5",
            s => 12 * (1 - s) / 5, _ => -12.0 / 5);
        internal static readonly Bound GuthMaynard = new("Guth-Maynard 2024", "30(1-σ)/13",
            s => 30 * (1 - s) / 13, _ => -30.0 / 13);
        internal static readonly Bound DensityHypothesis = new("Density hypothesis (conjecture)", "2(1-σ)",
            s => 2 * (1 - s), _ => -2);

        internal static readonly Bound[] Proven = { Ingham, Huxley, GuthMaynard };

        // The trivial bound N(sigma, T) <= N(T) ~ T log T gives exponent 1.
        internal static double BestProven(double sigma)
        {
            Validate(sigma);
            return Math.Min(1, Proven.Min(b => b.Exponent(sigma)));
        }

        internal static string BestProvenName(double sigma)
        {
            Validate(sigma);
            var best = Proven.OrderBy(b => b.Exponent(sigma)).First();
            return best.Exponent(sigma) < 1 ? best.Name : "trivial N(T)";
        }

        // Ingham and Guth-Maynard cross where 3/(2-sigma) = 30/13.
        internal const double InghamGuthMaynardCrossover = 0.7;

        private static void Validate(double sigma)
        {
            if (!double.IsFinite(sigma) || sigma < 0.5 || sigma > 1)
                throw new ArgumentOutOfRangeException(nameof(sigma), "Use 1/2 <= sigma <= 1.");
        }

        internal static Bitmap Render(out string report)
        {
            const int width = 1100, height = 720, left = 90, right = 330, top = 60, bottom = 80;
            int plotWidth = width - left - right, plotHeight = height - top - bottom;
            const double minS = 0.5, maxS = 1.0, minE = 0, maxE = 1.25;
            double pxPerS = plotWidth / (maxS - minS), pxPerE = plotHeight / (maxE - minE);
            PointF Map(double s, double e) => new((float)(left + (s - minS) * pxPerS), (float)(top + (maxE - e) * pxPerE));
            Color SlopeAt(double derivative) => SlopeColor.FromScreenTangent(pxPerS, -derivative * pxPerE) ?? Color.Gray;

            var bitmap = new Bitmap(width, height);
            using var g = System.Drawing.Graphics.FromImage(bitmap);
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.Clear(Color.FromArgb(18, 18, 24));
            using var axisPen = new Pen(Color.FromArgb(120, 120, 140));
            using var gridPen = new Pen(Color.FromArgb(40, 40, 52));
            using var font = new Font("Segoe UI", 10);
            using var bold = new Font("Segoe UI", 13, FontStyle.Bold);
            using var text = new SolidBrush(Color.Gainsboro);

            for (int i = 0; i <= 10; i++)
            {
                double s = minS + i * 0.05;
                var a = Map(s, minE);
                g.DrawLine(gridPen, a, Map(s, maxE));
                g.DrawString(s.ToString("0.00", CultureInfo.InvariantCulture), font, text, a.X - 14, a.Y + 6);
            }
            for (int i = 0; i <= 5; i++)
            {
                double e = i * 0.25;
                var a = Map(minS, e);
                g.DrawLine(gridPen, a, Map(maxS, e));
                g.DrawString(e.ToString("0.00", CultureInfo.InvariantCulture), font, text, a.X - 42, a.Y - 8);
            }
            g.DrawRectangle(axisPen, left, top, plotWidth, plotHeight);
            g.DrawString("Zeta zero-density exponents  N(σ,T) ≤ T^(E(σ)+o(1))   — line color = on-screen slope",
                bold, text, left, 18);
            g.DrawString("σ (real part)", font, text, left + plotWidth / 2 - 40, height - 40);
            g.DrawString("E(σ)", font, text, 20, top + plotHeight / 2);

            // Region the best proven bound still allows but the density hypothesis would rule out.
            var gap = new List<PointF>();
            for (int i = 0; i <= 200; i++) { double s = minS + i * (maxS - minS) / 200; gap.Add(Map(s, BestProven(s))); }
            for (int i = 200; i >= 0; i--) { double s = minS + i * (maxS - minS) / 200; gap.Add(Map(s, DensityHypothesis.Exponent(s))); }
            using (var gapBrush = new SolidBrush(Color.FromArgb(45, 255, 255, 255))) g.FillPolygon(gapBrush, gap.ToArray());

            void DrawCurve(Bound bound, float widthPx, DashStyle dash)
            {
                const int steps = 400;
                if (bound.Slope(minS) == bound.Slope(maxS))
                {
                    var points = Enumerable.Range(0, steps + 1).Select(i => minS + i * (maxS - minS) / steps)
                        .Select(s => Map(s, Math.Min(bound.Exponent(s), maxE))).ToArray();
                    using var linePen = new Pen(SlopeAt(bound.Slope(minS)), widthPx) { DashStyle = dash };
                    g.DrawLines(linePen, points);
                    return;
                }
                for (int i = 0; i < steps; i++)
                {
                    double s0 = minS + i * (maxS - minS) / steps, s1 = minS + (i + 1) * (maxS - minS) / steps;
                    double e0 = bound.Exponent(s0), e1 = bound.Exponent(s1);
                    if (e0 > maxE && e1 > maxE) continue;
                    using var pen = new Pen(SlopeAt(bound.Slope((s0 + s1) / 2)), widthPx) { DashStyle = dash };
                    g.DrawLine(pen, Map(s0, Math.Min(e0, maxE)), Map(s1, Math.Min(e1, maxE)));
                }
            }
            DrawCurve(Huxley, 2, DashStyle.Dash);
            DrawCurve(Ingham, 2, DashStyle.Solid);
            DrawCurve(DensityHypothesis, 2, DashStyle.Dot);
            DrawCurve(GuthMaynard, 4, DashStyle.Solid);

            // RH: no zeros with sigma > 1/2, so N(sigma, T) = 0 (exponent effectively -infinity).
            using (var rhPen = new Pen(Color.White, 3))
                g.DrawLine(rhPen, Map(0.5, 0), Map(0.5, maxE));
            using (var crossPen = new Pen(Color.FromArgb(160, 255, 255, 255)) { DashStyle = DashStyle.Dot })
                g.DrawLine(crossPen, Map(InghamGuthMaynardCrossover, minE), Map(InghamGuthMaynardCrossover, maxE));
            var cross = Map(InghamGuthMaynardCrossover, GuthMaynard.Exponent(InghamGuthMaynardCrossover));
            g.FillEllipse(Brushes.White, cross.X - 5, cross.Y - 5, 10, 10);
            g.DrawString("σ = 0.7: Guth-Maynard beats Ingham", font, text, cross.X + 8, cross.Y - 22);

            float ly = top + 4, lx = width - right + 20;
            void Legend(string label, Color color, string detail)
            {
                using var b = new SolidBrush(color);
                g.FillRectangle(b, lx, ly + 4, 22, 10);
                g.DrawString(label, font, text, lx + 30, ly);
                g.DrawString(detail, font, Brushes.Gray, lx + 30, ly + 17);
                ly += 44;
            }
            foreach (var b in new[] { GuthMaynard, Huxley, DensityHypothesis })
                Legend(b.Name, SlopeAt(b.Slope(0.75)), $"E = {b.Formula}, constant slope");
            Legend(Ingham.Name, SlopeAt(Ingham.Slope(0.75)), $"E = {Ingham.Formula}, slope varies");
            Legend("RH (σ = 1/2 only)", Color.White, "no zeros right of the line");
            Legend("shaded gap", Color.FromArgb(90, 255, 255, 255), "proven bound vs density hypothesis");
            g.DrawString("For a straight bound E = A(1-σ),\nthe slope color encodes A.\nColor does not prove RH.",
                font, Brushes.Gray, lx, ly + 6);

            var sb = new StringBuilder();
            sb.AppendLine("Zeta zero-density exponents (published bounds; not a proof of RH)");
            sb.AppendLine("sigma\tIngham\tHuxley\tGuthMaynard\tDensityHyp\tBestProven\tBestSource\tGM color");
            for (int i = 0; i <= 10; i++)
            {
                double s = 0.5 + i * 0.05;
                var c = SlopeAt(GuthMaynard.Slope(s));
                sb.AppendLine(string.Join("\t", new[] { s, Ingham.Exponent(s), Huxley.Exponent(s), GuthMaynard.Exponent(s),
                    DensityHypothesis.Exponent(s), BestProven(s) }.Select(v => v.ToString("0.000000", CultureInfo.InvariantCulture)))
                    + $"\t{BestProvenName(s)}\t#{c.R:X2}{c.G:X2}{c.B:X2}");
            }
            foreach (var b in new[] { Ingham, Huxley, GuthMaynard, DensityHypothesis })
            {
                var c = SlopeAt(b.Slope(0.75));
                sb.AppendLine($"{b.Name}: slope at σ=0.75 = {b.Slope(0.75).ToString("0.000000", CultureInfo.InvariantCulture)}, color #{c.R:X2}{c.G:X2}{c.B:X2}");
            }
            sb.AppendLine("Source: Guth & Maynard, arXiv:2405.20552, N(σ,T) ≤ T^(30(1-σ)/13+o(1)).");
            report = sb.ToString();
            return bitmap;
        }

        // produces: graph.riemann.zero_density.export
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
