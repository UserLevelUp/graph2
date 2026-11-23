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
        private static readonly Lazy<double[]> UnshiftedCrossings =
            new Lazy<double[]>(() => SignChanges(t => Z(t), MinT, MaxT).ToArray());

        internal sealed class Analysis
        {
            internal double MinT, MaxT;
            internal double ZetaOffset;
            internal bool CompareScales;
            internal int[] PrimeHeights = Array.Empty<int>();
            internal List<double> Zeros = new List<double>();
            internal List<double> ZeroSlopes = new List<double>();
            internal List<double> Turns = new List<double>();
            internal List<double> UnitCrossings = new List<double>();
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
            if (!double.IsFinite(previous)) throw new ArithmeticException("Non-finite function value.");
            for (int i = 1; i <= steps; i++)
            {
                double t = Math.Min(maxT, minT + i * ScanStep), value = f(t);
                if (!double.IsFinite(value)) throw new ArithmeticException("Non-finite function value.");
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
            if (previous == 0) roots.Add(previousT);
            return roots;
        }

        internal static (double Height, double Slope) FindNearestCrossing(double height)
        {
            CheckHeight(height);
            double[] crossings = UnshiftedCrossings.Value;
            if (crossings.Length == 0) throw new ArithmeticException("No unshifted Z sign crossings were found.");
            double nearest = crossings[0];
            foreach (double crossing in crossings.Skip(1))
                if (Math.Abs(crossing - height) < Math.Abs(nearest - height)) nearest = crossing;
            return (nearest, ZPrime(nearest));
        }

        internal static Analysis Analyze(double minT, double maxT, double zetaOffset = 0, bool compareScales = false)
        {
            CheckHeight(minT); CheckHeight(maxT);
            if (maxT <= minT) throw new ArgumentOutOfRangeException(nameof(maxT), "Upper height must exceed lower height.");
            if (!double.IsFinite(zetaOffset)) throw new ArgumentOutOfRangeException(nameof(zetaOffset));
            var analysis = new Analysis { MinT = minT, MaxT = maxT, ZetaOffset = zetaOffset, CompareScales = compareScales };
            double Function(double t) => Z(t, zetaOffset);
            double Derivative(double t) => ZPrime(t, zetaOffset);
            analysis.Zeros = SignChanges(Function, minT, maxT);
            analysis.ZeroSlopes = analysis.Zeros.Select(Derivative).ToList();
            analysis.Turns = SignChanges(Derivative, minT, maxT);
            if (compareScales) analysis.UnitCrossings = SignChanges(t => Function(t) - 1, minT, maxT);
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
        internal static Frame Compute(double minT, double maxT, bool overlay, double zetaOffset = 0,
            bool compareScales = false, bool showPrimes = false)
        {
            Analysis analysis = Analyze(minT, maxT, zetaOffset, compareScales);
            if (showPrimes)
                analysis.PrimeHeights = PrimePhaseExperiment.Primes((int)Math.Floor(maxT)).Where(p => p >= minT).ToArray();
            Bitmap image = Render(analysis, overlay);
            return new Frame(image, Report(analysis, overlay), analysis, overlay);
        }

        internal static string Report(Analysis a, bool overlay)
        {
            var text = new StringBuilder();
            string functionName = FunctionName(a.ZetaOffset);
            text.AppendLine(FormattableString.Invariant($"Critical line t = {a.MinT:G6} … {a.MaxT:G6}: {a.Zeros.Count} F=0 sign changes for {functionName}, {a.Turns.Count} derivative sign changes. F′ overlay {(overlay ? "on" : "off")}."));
            double minSlope = a.ZeroSlopes.Count == 0 ? double.NaN : a.ZeroSlopes.Min(Math.Abs);
            text.AppendLine(FormattableString.Invariant($"Smallest absolute derivative at an F=0 crossing: {minSlope:G4}. Gaps with other than one turn: {a.CrowdedGaps.Count}. Turns with |F| < 0.25: {a.NearMisses.Count}."));
            if (a.CompareScales)
            {
                if (a.UnitCrossings.Count > 0)
                {
                    double t = a.UnitCrossings[0], value = Z(t, a.ZetaOffset);
                    text.AppendLine(FormattableString.Invariant($"First sampled F=1 crossing: t={t:F9}, F={value:F9}, F/2={value / 2:F9}, 2F={2 * value:F9}."));
                }
                else text.AppendLine("No F=1 sign crossing found in this window.");
                text.AppendLine("F/2 and 2F use the same axes; nonzero output scaling preserves F=0 crossings and turning points. F=1 is not necessarily ζ=1.");
            }
            for (int i = 0; i < a.Zeros.Count; i++)
                text.AppendLine(FormattableString.Invariant($"F=0 crossing {i + 1}: t={a.Zeros[i]:F9}, F′={a.ZeroSlopes[i]:+0.0000;-0.0000}"));
            foreach (var gap in a.CrowdedGaps)
                text.AppendLine(FormattableString.Invariant($"crowded gap: t={gap.Left:F4} … {gap.Right:F4} has {gap.Turns} turns"));
            foreach (double turn in a.NearMisses)
                text.AppendLine(FormattableString.Invariant($"near miss: F′=0 at t={turn:F6} where F={Z(turn, a.ZetaOffset):+0.0000;-0.0000}"));
            if (a.PrimeHeights.Length > 0)
                text.AppendLine($"Integer prime heights (reference guides only): {string.Join(", ", a.PrimeHeights)}.");
            text.Append("F_c(t)=Re(e^(iθ(t))(ζ(1/2+it)+c)); c is added to ζ before rotation. For c≠0, F=0 does not imply ζ+c=0. Sampled floating-point Euler–Maclaurin values every 0.005; not a certified count or an RH proof.");
            return text.ToString();
        }

        private static Bitmap Render(Analysis a, bool overlay)
        {
            const int width = 1600, height = 900, left = 90, right = 1570;
            const int plotTop = 110, plotBottom = 600, stripTop = 650;
            double minT = a.MinT, maxT = a.MaxT;
            double zetaOffset = a.ZetaOffset;
            bool compareScales = a.CompareScales;
            int stripHeight = compareScales ? 24 : 46, stripGap = compareScales ? 12 : 22;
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
            double multiplier = compareScales ? 2 : 1;
            double yLimit = Math.Max(Math.Max(multiplier * z.Max(Math.Abs), multiplier * zp.Max(Math.Abs)), baseline.Max(Math.Abs)) * 1.08;
            if (!double.IsFinite(yLimit) || yLimit <= 0) throw new ArithmeticException("Unable to scale the critical-line plot.");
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
            if (compareScales)
            {
                g.DrawString("Solid: F. Dashed: F/2. Dotted: 2F. All use the same axes and slope-color rule.", body, muted, left, 57);
                g.DrawString((overlay ? "Thin: F′ colored by F″. " : "") +
                    (zetaOffset != 0 ? "Gray: original Hardy Z. F=0 is a projection crossing, not necessarily ζ+c=0." : "F is Hardy Z; scaling changes output, not the input σ."),
                    small, muted, left, 80);
            }
            else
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

            if (compareScales && a.UnitCrossings.Count > 0)
            {
                using var guide = new Pen(Color.FromArgb(120, 55, 230, 245)) { DashStyle = DashStyle.Dash };
                float x = X(a.UnitCrossings[0]);
                g.DrawLine(guide, x, plotTop, x, plotBottom);
            }
            if (a.PrimeHeights.Length > 0)
            {
                using var primeGuide = new Pen(Color.FromArgb(95, 155, 175, 200)) { DashStyle = DashStyle.Dot };
                using var primeTick = new Pen(Color.FromArgb(165, 185, 210));
                foreach (int prime in a.PrimeHeights)
                {
                    float x = X(prime), axis = Y(0);
                    g.DrawLine(primeGuide, x, plotTop, x, plotBottom);
                    g.DrawLine(primeTick, x, axis - 4, x, axis + 4);
                    string label = prime.ToString(CultureInfo.InvariantCulture);
                    float labelWidth = g.MeasureString(label, small).Width;
                    float labelX = Math.Clamp(x - labelWidth / 2, left, right - labelWidth);
                    g.DrawString(label, small, muted, labelX, plotTop + 1);
                }
            }
            if (zetaOffset != 0)
            {
                using var baselinePen = new Pen(Color.FromArgb(110, 150, 165, 185), 1.2f);
                for (int i = 1; i <= samples; i++)
                    g.DrawLine(baselinePen, X(ts[i - 1]), Y(baseline[i - 1]), X(ts[i]), Y(baseline[i]));
            }
            void DrawCurve(double[] values, double[] derivatives, double factor, float thickness, int period = 1, int visible = 1)
            {
                for (int i = 1; i <= samples; i++)
                {
                    if ((i - 1) % period >= visible) continue;
                    using var pen = new Pen(Slope(factor * derivatives[i]), thickness);
                    g.DrawLine(pen, X(ts[i - 1]), Y(factor * values[i - 1]), X(ts[i]), Y(factor * values[i]));
                }
            }
            if (overlay)
                DrawCurve(zp, zpp, 1, 1.4f);
            if (compareScales)
            {
                DrawCurve(z, zp, 2, 2.2f, 8, 3);
                DrawCurve(z, zp, 0.5, 2.2f, 15, 10);
            }
            DrawCurve(z, zp, 1, 3f);
            using var ring = new Pen(Color.White, 1.5f);
            using var dark = new SolidBrush(Background);
            foreach (double zero in a.Zeros)
            { g.FillEllipse(dark, X(zero) - 4, Y(0) - 4, 8, 8); g.DrawEllipse(ring, X(zero) - 4, Y(0) - 4, 8, 8); }
            if (compareScales && a.UnitCrossings.Count > 0)
            {
                double t = a.UnitCrossings[0], value = Z(t, zetaOffset);
                using var unitRing = new Pen(Color.FromArgb(55, 230, 245), 2f);
                foreach (double factor in new[] { 0.5, 1.0, 2.0 })
                    g.DrawEllipse(unitRing, X(t) - 5, Y(factor * value) - 5, 10, 10);
            }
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
                    g.DrawEllipse(alert, X(turn) - 11, Y(Z(turn, zetaOffset)) - 11, 22, 22);
            }

            var strips = new List<(string Name, double[] Derivatives, double Factor)>();
            if (compareScales) strips.Add(("F/2 slope", zp, 0.5));
            strips.Add(("F slope", zp, 1));
            if (compareScales) strips.Add(("2F slope", zp, 2));
            if (overlay) strips.Add(("F′ slope", zpp, 1));
            for (int row = 0; row < strips.Count; row++)
            {
                int top = stripTop + row * (stripHeight + stripGap);
                if (compareScales) g.SmoothingMode = SmoothingMode.None;
                for (int i = 0; i < samples; i++)
                {
                    Color color = Slope(strips[row].Factor * strips[row].Derivatives[i]);
                    if (compareScales)
                    {
                        using var brush = new SolidBrush(color);
                        g.FillRectangle(brush, left + i, top, 1, stripHeight);
                    }
                    else
                    {
                        using var pen = new Pen(color);
                        g.DrawLine(pen, left + i, top, left + i, top + stripHeight);
                    }
                }
                if (compareScales) g.SmoothingMode = SmoothingMode.AntiAlias;
                g.DrawRectangle(frame, left, top, right - left, stripHeight);
                g.DrawString(strips[row].Name, small, muted, 12, top + stripHeight / 2 - 8);
                foreach (double zero in a.Zeros)
                    g.DrawLine(Pens.White, X(zero), top + stripHeight - 8, X(zero), top + stripHeight);
            }
            int legendTop = stripTop + strips.Count * (stripHeight + stripGap) + 6;
            string summary = FormattableString.Invariant(
                $"{a.Zeros.Count} F=0 crossings (white ticks), {a.Turns.Count} turns, smallest |F′| at a crossing {(a.ZeroSlopes.Count == 0 ? double.NaN : a.ZeroSlopes.Min(Math.Abs)):G3}, ")
                + FormattableString.Invariant($"{a.CrowdedGaps.Count} gaps with other than one turn (red box), {a.NearMisses.Count} turns with |F| < 0.25 (red ring).");
            g.DrawString(summary, body, ink, left, legendTop);
            if (compareScales)
            {
                string unit = a.UnitCrossings.Count > 0
                    ? FormattableString.Invariant($"Cyan at t ≈ {a.UnitCrossings[0]:F4}: F=1, F/2=0.5, 2F=2. F=1 does not necessarily mean ζ=1.")
                    : "No F=1 sign crossing found in this window.";
                g.DrawString(unit, small, muted, left, legendTop + 26);
            }
            g.DrawString("Hue = on-screen slope: flat red, rising yellow/green, vertical cyan, falling blue/violet. Floating-point exploration; not an RH proof.",
                small, muted, left, legendTop + (compareScales ? 47 : 26));
            if (a.PrimeHeights.Length > 0)
                g.DrawString("Gray dotted guides: integer prime t values (visual references only).", small, muted,
                    left, legendTop + (compareScales ? 66 : 45));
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
