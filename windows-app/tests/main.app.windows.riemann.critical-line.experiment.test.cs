using System;
using System.Linq;

namespace Graphics
{
    internal static class ZetaCriticalLineTests
    {
        internal static void Run()
        {
            double[] known = { 14.134725141734694, 21.022039638771555, 25.010857580145689, 30.424876125859513,
                32.935061587739189, 37.586178158825671, 40.918719012147495, 43.327073280914999,
                48.005150881167159, 49.773832477672302 };
            var analysis = ZetaCriticalLine.Analyze(10, 50);
            SlopeColorTests.Check(analysis.Zeros.Count == known.Length, "All ten zeta zeros in [10, 50] are found.");
            SlopeColorTests.Check(analysis.Zeros.Zip(known).All(p => Math.Abs(p.First - p.Second) < 1e-9),
                "Critical-line zeros match published values.");

            const double h = 1e-5;
            foreach (double t in new[] { 14.134725141734694, 18.0, 33.3 })
            {
                double difference = (ZetaCriticalLine.Z(t + h) - ZetaCriticalLine.Z(t - h)) / (2 * h);
                SlopeColorTests.Check(Math.Abs(ZetaCriticalLine.ZPrime(t) - difference) < 1e-6, "Analytic Z′ matches a central difference.");
                foreach (double offset in new[] { 1.0, Math.PI })
                {
                    difference = (ZetaCriticalLine.Z(t + h, offset) - ZetaCriticalLine.Z(t - h, offset)) / (2 * h);
                    SlopeColorTests.Check(Math.Abs(ZetaCriticalLine.ZPrime(t, offset) - difference) < 1e-6,
                        "Shifted Hardy-function derivative matches a central difference.");
                    SlopeColorTests.Check(Math.Abs(ZetaCriticalLine.Z(t, offset) -
                        (ZetaCriticalLine.Z(t) + offset * Math.Cos(ZetaCriticalLine.Theta(t)))) < 1e-12,
                        "Adding a constant before phase rotation adds c cos(theta) to Hardy Z.");
                }
            }

            for (int i = 0; i + 1 < analysis.Zeros.Count; i++)
                SlopeColorTests.Check(analysis.Turns.Any(t => t > analysis.Zeros[i] && t < analysis.Zeros[i + 1]),
                    "Each pair of consecutive zeros encloses a Z′ turning point.");
            SlopeColorTests.Check(analysis.ZeroSlopes.All(s => Math.Abs(s) > 0.1), "Zeros in [10, 50] are simple crossings.");
            foreach (double offset in new[] { 1.0, Math.PI })
            {
                var shifted = ZetaCriticalLine.Analyze(10, 50, offset);
                SlopeColorTests.Check(shifted.Zeros.Count > 0 && shifted.Turns.Count > 0,
                    "Each shifted function has zeros and turning points in the comparison window.");
                SlopeColorTests.Check(shifted.Zeros.All(t => Math.Abs(ZetaCriticalLine.Z(t, offset)) < 1e-9),
                    "Reported shifted zeros solve the selected function.");
            }

            using var plain = ZetaCriticalLine.Compute(12, 17, false);
            using var overlaid = ZetaCriticalLine.Compute(12, 17, true);
            int changed = 0;
            for (int y = 110; y < 600; y += 3)
                for (int x = 90; x < 1570; x += 3)
                    if (plain.Image.GetPixel(x, y).ToArgb() != overlaid.Image.GetPixel(x, y).ToArgb()) changed++;
            SlopeColorTests.Check(changed > 100, "Turning on the overlay draws the Z′ curve.");
            SlopeColorTests.Throws<ArgumentOutOfRangeException>(() => ZetaCriticalLine.Z(5), "Heights below the supported range are rejected.");
            SlopeColorTests.Throws<ArgumentOutOfRangeException>(() => ZetaCriticalLine.Z(20, double.NaN), "Non-finite shifts are rejected.");
        }
    }
}
