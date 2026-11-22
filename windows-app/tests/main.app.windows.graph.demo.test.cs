using System;
using System.Numerics;

namespace Graphics
{
    internal static class DemoGraphTests
    {
        internal static void Run()
        {
            foreach (double zoom in new[] { 0.0, 0.5, -0.5, Math.E, 100.0 })
            foreach (double t in new[] { 0.0, 0.1, 1.0, 2.0, 3.0, 4.0, 1_000_000.0 })
            {
                var sample = DemoGraph.Sample(t, zoom);
                Complex cos = Complex.Sqrt(zoom * t * Math.Cos(t));
                Complex sin = Complex.Sqrt(zoom * t * Math.Sin(t));
                int oldX = cos.Imaginary == 0 ? (int)(cos.Real * 42) : -(int)(cos.Imaginary * 42);
                int oldY = sin.Imaginary == 0 ? (int)(sin.Real * 42) : -(int)(sin.Imaginary * 42);
                SlopeColorTests.Check((int)sample.X == oldX && (int)sample.Y == oldY,
                    $"Demo positions must match the original formula at t={t}, zoom={zoom}.");
            }

            foreach (double t in new[] { 0.01, 0.1, 0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 10.0, 20.0, 100.0,
                         Math.PI / 2 - 0.01, Math.PI / 2 + 0.01, Math.PI - 0.01, Math.PI + 0.01 })
            {
                const double h = 1e-4;
                var sample = DemoGraph.Sample(t, Math.E);
                var plus = DemoGraph.Sample(t + h, Math.E);
                var plus2 = DemoGraph.Sample(t + 2 * h, Math.E);
                var minus = DemoGraph.Sample(t - h, Math.E);
                var minus2 = DemoGraph.Sample(t - 2 * h, Math.E);
                double dx = -plus2.X + 8 * plus.X - 8 * minus.X + minus2.X;
                double dy = -plus2.Y + 8 * plus.Y - 8 * minus.Y + minus2.Y;
                double cross = sample.TangentX * dy - sample.TangentY * dx;
                double magnitude = Math.Sqrt((sample.TangentX * sample.TangentX + sample.TangentY * sample.TangentY)
                    * (dx * dx + dy * dy));
                SlopeColorTests.Check(magnitude > 0 && Math.Abs(cross) / magnitude < 2e-6,
                    $"Analytic tangent differs from a refined numerical derivative at t={t}.");
            }

            // Independent 256-bit Julia BigFloat derivatives, using the exact binary64 inputs.
            foreach (var reference in new[]
            {
                (t: 0.01, hue: 337.37793107968508),
                (t: 1.0, hue: 149.56699450588309),
                (t: 0.8603335890193797, hue: 180.0),
                (t: 2.028757838110434, hue: 1.3199998583420444e-14),
                (t: Math.PI / 2 - 1e-12, hue: 7.295672820949784e-05),
                (t: Math.PI - 1e-12, hue: 180.00003647948074),
                (t: 100.0, hue: 229.43772755989684),
                (t: 1_000_000.0, hue: 205.72893744224234),
                (t: 1_499_999_999.0, hue: 185.66126402032631)
            })
            {
                var sample = DemoGraph.Sample(reference.t, Math.E);
                double angle = Math.Atan2(-sample.TangentY, sample.TangentX);
                if (angle < 0) angle += Math.PI;
                if (angle >= Math.PI) angle -= Math.PI;
                double difference = Math.Abs(angle / Math.PI * 360 - reference.hue);
                difference = Math.Min(difference, 360 - difference);
                SlopeColorTests.Check(difference < 5e-10,
                    $"Tangent hue disagrees with the high-precision reference at t={reference.t}.");
            }

            var origin = DemoGraph.Sample(0, Math.E);
            SlopeColorTests.Check(SlopeColorTests.ColorOf(origin.TangentX, origin.TangentY).ToArgb()
                == SlopeColorTests.ColorOf(1, 0).ToArgb(), "The origin has a limiting horizontal tangent.");
            foreach (double t in new[] { -1e-8, 1e-8 })
            {
                var nearOrigin = DemoGraph.Sample(t, Math.E);
                SlopeColorTests.Check(Math.Abs(nearOrigin.TangentY / nearOrigin.TangentX) < 0.001,
                    "The tangent approaches horizontal on both sides of the origin.");
            }

            var stationary = DemoGraph.Sample(1, 0);
            SlopeColorTests.Check(SlopeColor.FromScreenTangent(stationary.TangentX, stationary.TangentY) == null,
                "A zero-zoom graph has no tangent direction.");
            var underflow = DemoGraph.Sample(double.Epsilon, double.Epsilon);
            SlopeColorTests.Check(SlopeColor.FromScreenTangent(underflow.TangentX, underflow.TangentY) == null,
                "A numerically underflowed sample has no available tangent direction.");
            var normal = DemoGraph.Sample(1, Math.E);
            var scaled = DemoGraph.Sample(1, 100);
            var reflected = DemoGraph.Sample(1, -Math.E);
            SlopeColorTests.Check(SlopeColorTests.ColorOf(normal.TangentX, normal.TangentY).ToArgb()
                == SlopeColorTests.ColorOf(scaled.TangentX, scaled.TangentY).ToArgb(), "Zoom does not alter slope color.");
            SlopeColorTests.Check(SlopeColorTests.ColorOf(normal.TangentX, normal.TangentY).ToArgb()
                == SlopeColorTests.ColorOf(reflected.TangentX, reflected.TangentY).ToArgb(),
                "Reflecting both axes preserves the unoriented slope color.");
            SlopeColorTests.Check(SlopeColorTests.ColorOf(normal.TangentX, normal.TangentY).ToArgb()
                != SlopeColorTests.ColorOf((int)normal.X, (int)normal.Y).ToArgb(),
                "The local tangent is not the previous coarse pixel chord.");
            SlopeColorTests.Throws<ArgumentOutOfRangeException>(() => DemoGraph.Sample(double.NaN, 1), "Invalid parameter is rejected.");
            SlopeColorTests.Throws<ArithmeticException>(() => DemoGraph.Sample(double.MaxValue, 2), "Overflow is reported.");
        }
    }
}
