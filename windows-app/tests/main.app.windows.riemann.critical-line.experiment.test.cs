using System;
using System.Linq;
using System.Numerics;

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

            var lookup11 = ZetaCriticalLine.FindNearestCrossing(11);
            var lookup13 = ZetaCriticalLine.FindNearestCrossing(13);
            var lookup23 = ZetaCriticalLine.FindNearestCrossing(23);
            SlopeColorTests.Check(Math.Abs(lookup11.Height - known[0]) < 1e-9
                && Math.Abs(lookup13.Height - known[0]) < 1e-9,
                "Different input heights can select the same nearest unshifted crossing.");
            SlopeColorTests.Check(Math.Abs(lookup23.Height - known[1]) < 1e-9
                && Math.Abs(lookup23.Slope - ZetaCriticalLine.ZPrime(known[1])) < 1e-9,
                "The lookup returns the nearest unshifted crossing and its slope.");
            SlopeColorTests.Check(Math.Abs(ZetaCriticalLine.FindNearestCrossing(23.05).Height - known[2]) < 1e-9,
                "The lookup switches to the closer crossing across the midpoint.");
            SlopeColorTests.Check(Math.Abs(ZetaCriticalLine.FindNearestCrossing(100).Height - 98.8311942181937) < 1e-9,
                "The lookup includes the upper supported height.");
            SlopeColorTests.Throws<ArgumentOutOfRangeException>(() => ZetaCriticalLine.FindNearestCrossing(double.NaN),
                "Non-finite lookup heights are rejected.");
            SlopeColorTests.Throws<ArgumentOutOfRangeException>(() => ZetaCriticalLine.FindNearestCrossing(9),
                "Lookup heights outside the supported range are rejected.");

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

            using var primeGuides = ZetaCriticalLine.Compute(12, 17, false, showPrimes: true);
            SlopeColorTests.Check(primeGuides.Analysis.PrimeHeights.SequenceEqual(new[] { 13, 17 })
                && primeGuides.Analysis.Zeros.SequenceEqual(plain.Analysis.Zeros),
                "Prime guides include an exact prime endpoint, exclude composites, and do not change the scan.");
            int guidePixels = Enumerable.Range(140, 400).Count(y =>
                primeGuides.Image.GetPixel(386, y).ToArgb() != plain.Image.GetPixel(386, y).ToArgb());
            SlopeColorTests.Check(guidePixels > 40, "Enabling the overlay draws a guide at the plotted position of t=13.");
            using var noPrimes = ZetaCriticalLine.Compute(13.01, 16.99, false, showPrimes: true);
            SlopeColorTests.Check(noPrimes.Analysis.PrimeHeights.Length == 0,
                "A fractional range excludes primes just outside its bounds.");

            using var comparison = ZetaCriticalLine.Compute(12, 17, true, 0, true);
            SlopeColorTests.Check(comparison.Analysis.Zeros.SequenceEqual(overlaid.Analysis.Zeros)
                && comparison.Analysis.Turns.SequenceEqual(overlaid.Analysis.Turns),
                "Output scaling preserves the original crossings and turns.");
            SlopeColorTests.Check(comparison.Analysis.UnitCrossings.Count > 0, "The F=1 crossing is found.");
            double firstUnit = comparison.Analysis.UnitCrossings[0], unitValue = ZetaCriticalLine.Z(firstUnit);
            SlopeColorTests.Check(Math.Abs(unitValue - 1) < 1e-10
                && Math.Abs(unitValue / 2 - 0.5) < 1e-10 && Math.Abs(2 * unitValue - 2) < 1e-10,
                "The marked F=1 crossing gives 0.5 and 2 on the scaled curves.");
            SlopeColorTests.Check(comparison.Report.Contains("F/2=") && comparison.Report.Contains("2F="),
                "The comparison report includes the scaled values.");

            const int samples = 1480, sampleIndex = 888;
            double max = 0;
            for (int i = 0; i <= samples; i++)
            {
                double t = 12 + 5.0 * i / samples;
                max = Math.Max(max, Math.Max(Math.Abs(ZetaCriticalLine.Z(t)), Math.Abs(ZetaCriticalLine.ZPrime(t))));
            }
            double pixelsPerT = samples / 5.0, pixelsPerUnit = 490 / (2 * (2 * max * 1.08));
            double sampleT = 12 + 5.0 * sampleIndex / samples;
            double derivative = ZetaCriticalLine.ZPrime(sampleT);
            int halfColor = SlopeColorTests.ColorOf(pixelsPerT, -0.5 * derivative * pixelsPerUnit).ToArgb();
            int doubleColor = SlopeColorTests.ColorOf(pixelsPerT, -2 * derivative * pixelsPerUnit).ToArgb();
            SlopeColorTests.Check(halfColor != doubleColor
                && comparison.Image.GetPixel(90 + sampleIndex, 650 + 12).ToArgb() == halfColor
                && comparison.Image.GetPixel(90 + sampleIndex, 650 + 2 * 36 + 12).ToArgb() == doubleColor,
                "Both scaled slope strips use their own derivatives on common axes.");

            var shiftedComparison = ZetaCriticalLine.Analyze(12, 17, 1, true);
            SlopeColorTests.Check(shiftedComparison.UnitCrossings.Any(t => Math.Abs(ZetaCriticalLine.Z(t, 1) - 1) < 1e-10),
                "The F=1 crossing uses the selected shifted function.");
            double shiftedCrossing = shiftedComparison.Zeros[0];
            SlopeColorTests.Check((ZetaSwitchExperiment.Evaluate(new Complex(0.5, shiftedCrossing)) + Complex.One).Magnitude > 0.01
                && ZetaCriticalLine.Report(shiftedComparison, false).Contains("F=0 does not imply ζ+c=0"),
                "A shifted projection crossing is not presented as a complex zeta zero.");
            SlopeColorTests.Throws<ArgumentOutOfRangeException>(() => ZetaCriticalLine.Z(5), "Heights below the supported range are rejected.");
            SlopeColorTests.Throws<ArgumentOutOfRangeException>(() => ZetaCriticalLine.Z(20, double.NaN), "Non-finite shifts are rejected.");
        }
    }
}
