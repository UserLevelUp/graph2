using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Numerics;
using System.Text;

namespace Graphics
{
    // defines: graph.riemann.critical_line.model
    // consumes: graph.riemann.switch.model
    internal static class ZetaCriticalLine
    {
        internal const double MinT = 10;
        internal const double MaxT = 100;
        private const double ScanStep = 0.005;
        private const double SecondStep = 1e-4;
        private static readonly Color Background = Color.FromArgb(13, 18, 30);
        private static readonly Color Ink = Color.FromArgb(237, 242, 251);
        private static readonly Color Muted = Color.FromArgb(174, 188, 208);

        internal sealed class Analysis
        {
            internal double MinT, MaxT;
            internal double ZetaOffset;
            internal List<double> Zeros = new List<double>();
            internal List<double> ZeroSlopes = new List<double>();
            internal List<double> Turns = new List<double>();
            internal List<(double Left, double Right, int Turns)> CrowdedGaps = new List<(double, double, int)>();
            internal List<double> NearMisses = new List<double>();
        }

        internal sealed class Frame : IDisposable
        {
            internal Bitmap Image { get; }
            internal string Report { get; }
            internal Analysis Analysis { get; }
            internal bool Overlay { get; }
            internal Frame(Bitmap image, string report, Analysis analysis, bool overlay)
            { Image = image; Report = report; Analysis = analysis; Overlay = overlay; }
            public void Dispose() => Image.Dispose();
        }

        // Riemann-Siegel theta asymptotic series; accurate far beyond display precision for t >= 10.
        internal static double Theta(double t) => t / 2 * Math.Log(t / (2 * Math.PI)) - t / 2 - Math.PI / 8
            + 1 / (48 * t) + 7 / (5760 * Math.Pow(t, 3)) + 31 / (80640 * Math.Pow(t, 5));
        internal static double ThetaPrime(double t) => Math.Log(t / (2 * Math.PI)) / 2
            - 1 / (48 * t * t) - 7 / (1920 * Math.Pow(t, 4)) - 31 / (16128 * Math.Pow(t, 6));

        private static void CheckHeight(double t)
        {
            if (!double.IsFinite(t) || t < MinT || t > MaxT)
                throw new ArgumentOutOfRangeException(nameof(t), $"Choose {MinT} <= t <= {MaxT}.");
        }

        // Hardy Z(t) = e^{i theta(t)} zeta(1/2 + it) is real on the critical line.
        internal static double Z(double t, double zetaOffset = 0)
        {
            CheckHeight(t);
            if (!double.IsFinite(zetaOffset)) throw new ArgumentOutOfRangeException(nameof(zetaOffset));
            Complex phase = Complex.FromPolarCoordinates(1, Theta(t));
            return (phase * (ZetaSwitchExperiment.Evaluate(new Complex(0.5, t)) + zetaOffset)).Real;
        }

        // First derivative: d/dt [e^{i theta} zeta(1/2+it)] = i e^{i theta} (theta' zeta + zeta').
        internal static double ZPrime(double t, double zetaOffset = 0)
        {
            CheckHeight(t);
            if (!double.IsFinite(zetaOffset)) throw new ArgumentOutOfRangeException(nameof(zetaOffset));
            var s = new Complex(0.5, t);
            Complex value = ZetaSwitchExperiment.Evaluate(s), derivative = ZetaSwitchExperiment.Derivative(s);
            double theta = Theta(t), thetaPrime = ThetaPrime(t);
            Complex phase = Complex.FromPolarCoordinates(1, theta);
            return (phase * Complex.ImaginaryOne * (thetaPrime * (value + zetaOffset) + derivative)).Real;
        }

        internal static double ZSecond(double t, double zetaOffset = 0)
        {
            CheckHeight(t);
            double lo = Math.Max(MinT, t - SecondStep), hi = Math.Min(MaxT, t + SecondStep);
            return (ZPrime(hi, zetaOffset) - ZPrime(lo, zetaOffset)) / (hi - lo);
        }

        private static List<double> SignChanges(Func<double, double> f, double minT, double maxT)
        {
            var roots = new List<double>();
            int steps = (int)Math.Ceiling((maxT - minT) / ScanStep);
            double previousT = minT, previous = f(minT);
            for (int i = 1; i <= steps; i++)
            {
                double t = Math.Min(maxT, minT + i * ScanStep), value = f(t);
                if (!double.IsFinite(value)) throw new ArithmeticException("Non-finite Hardy Z value.");
                if (previous == 0) roots.Add(previousT);
                else if (Math.Sign(previous) == -Math.Sign(value))
                {
                    double lo = previousT, hi = t, flo = previous;
                    for (int j = 0; j < 60 && hi - lo > 1e-13; j++)
                    {
                        double mid = (lo + hi) / 2, fm = f(mid);
                        if (Math.Sign(fm) == Math.Sign(flo)) { lo = mid; flo = fm; } else hi = mid;
                    }
                    roots.Add((lo + hi) / 2);
                }
                previousT = t; previous = value;
            }
            return roots;
        }

        internal static Analysis Analyze(double minT, double maxT, double zetaOffset = 0)
        {
            CheckHeight(minT); CheckHeight(maxT);
            if (maxT <= minT) throw new ArgumentOutOfRangeException(nameof(maxT), "Upper height must exceed lower height.");
            if (!double.IsFinite(zetaOffset)) throw new ArgumentOutOfRangeException(nameof(zetaOffset));
            var analysis = new Analysis { MinT = minT, MaxT = maxT, ZetaOffset = zetaOffset };
            double Function(double t) => Z(t, zetaOffset);
            double Derivative(double t) => ZPrime(t, zetaOffset);
            analysis.Zeros = SignChanges(Function, minT, maxT);
            analysis.ZeroSlopes = analysis.Zeros.Select(Derivative).ToList();
            analysis.Turns = SignChanges(Derivative, minT, maxT);
            for (int i = 0; i + 1 < analysis.Zeros.Count; i++)
            {
                double left = analysis.Zeros[i], right = analysis.Zeros[i + 1];
                int turns = analysis.Turns.Count(t => t > left && t < right);
                // Rolle guarantees at least one turn; more means Z turned back before reaching zero.
                if (turns != 1) analysis.CrowdedGaps.Add((left, right, turns));
            }
            foreach (double turn in analysis.Turns)
                if (Math.Abs(Function(turn)) < 0.25) analysis.NearMisses.Add(turn);
            return analysis;
        }

        // defines: graph.riemann.critical_line.render
        internal static Frame Compute(double minT, double maxT, bool overlay, double zetaOffset = 0)
        {
            Analysis analysis = Analyze(minT, maxT, zetaOffset);
            Bitmap image = Render(analysis, overlay);
            return new Frame(image, Report(analysis, overlay), analysis, overlay);
        }

        internal static string Report(Analysis a, bool overlay)
        {
            var text = new StringBuilder();
            string functionName = FunctionName(a.ZetaOffset);
            text.AppendLine(FormattableString.Invariant($"Critical line t = {a.MinT:G6} … {a.MaxT:G6}: {a.Zeros.Count} {functionName} sign changes, {a.Turns.Count} derivative sign changes. F′ overlay {(overlay ? "on" : "off")}."));
            double minSlope = a.ZeroSlopes.Count == 0 ? double.NaN : a.ZeroSlopes.Min(Math.Abs);
            text.AppendLine(FormattableString.Invariant($"Smallest absolute derivative at a zero: {minSlope:G4}. Gaps with other than one turn: {a.CrowdedGaps.Count}. Turns with |F| < 0.25: {a.NearMisses.Count}."));
            for (int i = 0; i < a.Zeros.Count; i++)
                text.AppendLine(FormattableString.Invariant($"zero {i + 1}: t={a.Zeros[i]:F9}, F′={a.ZeroSlopes[i]:+0.0000;-0.0000}"));
            foreach (var gap in a.CrowdedGaps)
                text.AppendLine(FormattableString.Invariant($"crowded gap: t={gap.Left:F4} … {gap.Right:F4} has {gap.Turns} turns"));
            foreach (double turn in a.NearMisses)
                text.AppendLine(FormattableString.Invariant($"near miss: F′=0 at t={turn:F6} where F={Z(turn, a.ZetaOffset):+0.0000;-0.0000}"));
            text.Append("F_c(t)=Re(e^(iθ(t))(ζ(1/2+it)+c)); c is added to ζ before rotation. Sampled floating-point Euler–Maclaurin values every 0.005; not a certified zero count or an RH proof.");
            return text.ToString();
        }

        private static Bitmap Render(Analysis a, bool overlay)
        {
            const int width = 1600, height = 900, left = 90, right = 1570;
            const int plotTop = 110, plotBottom = 600, stripTop = 650, stripHeight = 46, stripGap = 22;
            double minT = a.MinT, maxT = a.MaxT;
            double zetaOffset = a.ZetaOffset;
            int samples = right - left;
            var ts = new double[samples + 1];
            var z = new double[samples + 1];
            var zp = new double[samples + 1];
            var zpp = new double[samples + 1];
            for (int i = 0; i <= samples; i++)
            {
                ts[i] = minT + (maxT - minT) * i / samples;
                z[i] = Z(ts[i], zetaOffset); zp[i] = ZPrime(ts[i], zetaOffset); zpp[i] = ZSecond(ts[i], zetaOffset);
            }
            double[] baseline = zetaOffset == 0 ? z : ts.Select(t => Z(t)).ToArray();
            // One shared scale for both curves, so toggling the overlay never recolors Z.
            double yLimit = Math.Max(Math.Max(z.Max(Math.Abs), zp.Max(Math.Abs)), baseline.Max(Math.Abs)) * 1.08;
            double pixelsPerT = (right - left) / (maxT - minT);
            double pixelsPerUnit = (plotBottom - plotTop) / (2 * yLimit);
            float X(double t) => (float)(left + (t - minT) * pixelsPerT);
            float Y(double v) => (float)((plotTop + plotBottom) / 2.0 - v * pixelsPerUnit);
            Color Slope(double derivative) => SlopeColor.FromScreenTangent(pixelsPerT, -derivative * pixelsPerUnit) ?? Color.Gray;

            var image = new Bitmap(width, height);
            using var g = System.Drawing.Graphics.FromImage(image);
            g.Clear(Background);
            g.SmoothingMode = SmoothingMode.AntiAlias;
            g.TextRenderingHint = System.Drawing.Text.TextRenderingHint.AntiAliasGridFit;
            using var title = new Font("Segoe UI", 26, FontStyle.Bold, GraphicsUnit.Pixel);
            using var body = new Font("Segoe UI", 15, FontStyle.Regular, GraphicsUnit.Pixel);
            using var small = new Font("Segoe UI", 12, FontStyle.Regular, GraphicsUnit.Pixel);
            using var ink = new SolidBrush(Ink);
            using var muted = new SolidBrush(Muted);
            using var frame = new Pen(Color.FromArgb(83, 99, 123));
            string functionName = FunctionName(zetaOffset);
            g.DrawString(FormattableString.Invariant($"Critical line σ = ½,  {functionName},  t = {minT:G6} … {maxT:G6}"), title, ink, left, 18);
            g.DrawString(overlay
                ? "Thick: selected F colored by F′. Thin: F′ colored by F″. Gray: original Hardy Z. ◇ = F′ = 0 (turning point of F)."
                : "Selected F colored by F′. Gray: original Hardy Z for comparison. Turn on the derivative overlay to compare F′ and its slope colors.", body, muted, left, 60);
            g.DrawRectangle(frame, left, plotTop, right - left, plotBottom - plotTop);
            g.DrawLine(frame, left, Y(0), right, Y(0));
            foreach (double v in new[] { -yLimit / 1.08, 0, yLimit / 1.08 })
            {
                string label = v.ToString("G3", CultureInfo.InvariantCulture);
                SizeF size = g.MeasureString(label, small);
                g.DrawString(label, small, muted, left - 8 - size.Width, Y(v) - 8);
            }
            for (int k = 0; k <= 10; k++)
            {
                double t = minT + (maxT - minT) * k / 10;
                string label = t.ToString("G5", CultureInfo.InvariantCulture);
                SizeF size = g.MeasureString(label, small);
                g.DrawString(label, small, muted, X(t) - size.Width / 2, plotBottom + 6);
            }

            if (zetaOffset != 0)
            {
                using var baselinePen = new Pen(Color.FromArgb(110, 150, 165, 185), 1.2f);
                for (int i = 1; i <= samples; i++)
                    g.DrawLine(baselinePen, X(ts[i - 1]), Y(baseline[i - 1]), X(ts[i]), Y(baseline[i]));
            }
            if (overlay)
                for (int i = 1; i <= samples; i++)
                {
                    using var pen = new Pen(Slope(zpp[i]), 1.4f);
                    g.DrawLine(pen, X(ts[i - 1]), Y(zp[i - 1]), X(ts[i]), Y(zp[i]));
                }
            for (int i = 1; i <= samples; i++)
            {
                using var pen = new Pen(Slope(zp[i]), 3f);
                g.DrawLine(pen, X(ts[i - 1]), Y(z[i - 1]), X(ts[i]), Y(z[i]));
            }
            using var ring = new Pen(Color.White, 1.5f);
            using var dark = new SolidBrush(Background);
            foreach (double zero in a.Zeros)
            { g.FillEllipse(dark, X(zero) - 4, Y(0) - 4, 8, 8); g.DrawEllipse(ring, X(zero) - 4, Y(0) - 4, 8, 8); }
            if (overlay)
            {
                using var turnPen = new Pen(Color.FromArgb(255, 214, 92), 1.5f);
                foreach (double turn in a.Turns)
                {
                    float x = X(turn), y = Y(Z(turn, zetaOffset));
                    g.DrawPolygon(turnPen, new[] { new PointF(x, y - 6), new PointF(x + 6, y), new PointF(x, y + 6), new PointF(x - 6, y) });
                }
                using var alert = new Pen(Color.FromArgb(255, 90, 90), 2f) { DashStyle = DashStyle.Dash };
                foreach (var gap in a.CrowdedGaps)
                    g.DrawRectangle(alert, X(gap.Left), plotTop + 2, X(gap.Right) - X(gap.Left), plotBottom - plotTop - 4);
                foreach (double turn in a.NearMisses)
                    g.DrawEllipse(alert, X(turn) - 11, Y(Z(turn)) - 11, 22, 22);
            }

            // Slope-color strips: each column is the hue a curve has at that t.
            int rows = overlay ? 2 : 1;
            string[] names = { "F slope", "F′ slope" };
            for (int row = 0; row < rows; row++)
            {
                int top = stripTop + row * (stripHeight + stripGap);
                for (int i = 0; i < samples; i++)
                {
                    using var pen = new Pen(Slope(row == 0 ? zp[i] : zpp[i]));
                    g.DrawLine(pen, left + i, top, left + i, top + stripHeight);
                }
                g.DrawRectangle(frame, left, top, right - left, stripHeight);
                g.DrawString(names[row], small, muted, 12, top + stripHeight / 2 - 8);
                foreach (double zero in a.Zeros)
                    g.DrawLine(Pens.White, X(zero), top + stripHeight - 8, X(zero), top + stripHeight);
            }
            int legendTop = stripTop + rows * (stripHeight + stripGap) + 6;
            string summary = FormattableString.Invariant(
                $"{a.Zeros.Count} zeros (white ticks), {a.Turns.Count} turns, smallest |F′| at a zero {(a.ZeroSlopes.Count == 0 ? double.NaN : a.ZeroSlopes.Min(Math.Abs)):G3}, ")
                + FormattableString.Invariant($"{a.CrowdedGaps.Count} gaps with extra turns (red box), {a.NearMisses.Count} turns with |F| < 0.25 (red ring).");
            g.DrawString(summary, body, ink, left, legendTop);
            g.DrawString("Hue = on-screen slope: flat red, rising yellow/green, vertical cyan, falling blue/violet. Floating-point exploration; not an RH proof.",
                small, muted, left, legendTop + 26);
            return image;
        }

        private static string FunctionName(double offset) => offset switch
        {
            0 => "Z(t)",
            1 => "F₁(t) = Re(e^(iθ)(ζ+1))",
            _ when offset == Math.PI => "Fπ(t) = Re(e^(iθ)(ζ+π))",
            _ => $"F{offset.ToString("G5", CultureInfo.InvariantCulture)}(t)"
        };

        // produces: graph.riemann.critical_line.export
        internal static void Export(string pngPath, Frame frame)
        {
            string path = Path.GetFullPath(pngPath);
            Directory.CreateDirectory(Path.GetDirectoryName(path));
            frame.Image.Save(path, ImageFormat.Png);
            File.WriteAllText(Path.ChangeExtension(path, ".txt"), frame.Report);
        }
    }
}
