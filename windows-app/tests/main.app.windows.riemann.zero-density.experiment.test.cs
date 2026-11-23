using System;

namespace Graphics
{
    internal static class ZetaZeroDensityTests
    {
        internal static void Run()
        {
            SlopeColorTests.Check(Math.Abs(ZetaZeroDensity.GuthMaynard.Exponent(0.7) - ZetaZeroDensity.Ingham.Exponent(0.7)) < 1e-12,
                "Ingham and Guth-Maynard meet at sigma = 0.7.");
            SlopeColorTests.Check(ZetaZeroDensity.BestProvenName(0.65) == ZetaZeroDensity.Ingham.Name
                && ZetaZeroDensity.BestProvenName(0.75) == ZetaZeroDensity.GuthMaynard.Name,
                "Ingham is best below 0.7 and Guth-Maynard above it.");
            SlopeColorTests.Check(ZetaZeroDensity.BestProven(0.5) == 1 && ZetaZeroDensity.BestProven(1) == 0,
                "Best proven exponent runs from 1 at the critical line to 0 at sigma = 1.");
            bool neverBeatsDensity = true;
            for (double s = 0.5; s <= 1; s += 0.01)
                neverBeatsDensity &= ZetaZeroDensity.BestProven(s) >= ZetaZeroDensity.DensityHypothesis.Exponent(s) - 1e-12;
            SlopeColorTests.Check(neverBeatsDensity, "No proven bound beats the density hypothesis.");
            SlopeColorTests.Throws<ArgumentOutOfRangeException>(() => ZetaZeroDensity.BestProven(0.4),
                "Sigma left of the critical line is rejected.");
            using var image = ZetaZeroDensity.Render(out string report);
            SlopeColorTests.Check(image.Width == 1100 && report.Contains("arXiv:2405.20552"),
                "The zero-density graph renders with its source.");
        }
    }
}
