using System;
using System.Collections.Generic;
using System.Drawing;

namespace Graphics
{
    internal static class SlopeColorTests
    {
        private static int checks;

        internal static void Check(bool condition, string description)
        {
            checks++;
            if (!condition) throw new InvalidOperationException(description);
        }

        internal static Color ColorOf(double dx, double dy) =>
            SlopeColor.FromScreenTangent(dx, dy) ?? throw new InvalidOperationException("Expected a defined slope.");

        private static void ColorIs(double dx, double dy, int red, int green, int blue, string description) =>
            Check(ColorOf(dx, dy).ToArgb() == Color.FromArgb(red, green, blue).ToArgb(), description);

        internal static void Throws<T>(Action action, string description) where T : Exception
        {
            try { action(); }
            catch (T) { Check(true, description); return; }
            Check(false, description);
        }

        private static void Main()
        {
            ColorIs(1, 0, 255, 0, 0, "Horizontal slope.");
            ColorIs(-1, 0, 255, 0, 0, "Horizontal slope reversed.");
            ColorIs(1, -1, 128, 255, 0, "Positive slope with screen Y inverted.");
            ColorIs(0, -1, 0, 255, 255, "Vertical slope.");
            ColorIs(0, 1, 0, 255, 255, "Vertical slope reversed.");
            ColorIs(1, 1, 128, 0, 255, "Negative slope with screen Y inverted.");
            Check(ColorOf(3, -7).ToArgb() == ColorOf(-3, 7).ToArgb(), "Opposite directions have equal slope colors.");
            Check(ColorOf(1e-300, 2e-300).ToArgb() == ColorOf(1e300, 2e300).ToArgb(),
                "Color is independent of tangent magnitude.");
            Check(ColorOf(double.Epsilon, double.Epsilon).ToArgb() == ColorOf(1, 1).ToArgb(),
                "Subnormal tangent components preserve the slope.");
            Check(SlopeColor.FromScreenTangent(0, 0) == null, "A zero tangent has no slope color.");
            Throws<ArgumentOutOfRangeException>(() => SlopeColor.FromScreenTangent(double.NaN, 1), "NaN is rejected.");
            Throws<ArgumentOutOfRangeException>(() => SlopeColor.FromScreenTangent(1, double.PositiveInfinity), "Infinity is rejected.");

            Color above = ColorOf(1, -0.02), below = ColorOf(1, 0.02);
            int seamDistance = Math.Abs(above.R - below.R) + Math.Abs(above.G - below.G) + Math.Abs(above.B - below.B);
            Check(seamDistance <= 20, "Color remains continuous across horizontal.");

            var colors = new HashSet<int>();
            for (int i = 0; i < 15_300; i++)
            {
                double angle = Math.PI * i / 15_300;
                colors.Add(ColorOf(Math.Cos(angle), -Math.Sin(angle)).ToArgb());
            }
            Check(colors.Count == 1_530, "The 8-bit hue palette has 1,530 distinguishable RGB values.");

            DemoGraphTests.Run();
            GraphSurfaceTests.Run();
            ZetaCriticalLineTests.Run();
            ZetaZeroDensityTests.Run();
            ComplexPhaseSlopeTests.Run();
            Console.WriteLine($"{checks} slope-color, demo-tangent, graph-surface, critical-line, zero-density, and complex phase-slope checks passed.");
        }
    }
}
