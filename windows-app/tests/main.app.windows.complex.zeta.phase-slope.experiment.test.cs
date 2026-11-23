using System;
using System.Numerics;

namespace Graphics
{
    internal static class ComplexPhaseSlopeTests
    {
        internal static void Run()
        {
            var (zeroPhase, zeroSlope) = ComplexPhaseSlope.Winding(new Complex(0.5, ComplexPhaseSlope.Zeros[0]), 0.25);
            SlopeColorTests.Check(Math.Abs(zeroPhase - 1) < 1e-6 && Math.Abs(zeroSlope - 2) < 1e-6,
                "A simple zeta zero has one phase turn and two isophase slope-hue turns.");
            var (controlPhase, controlSlope) = ComplexPhaseSlope.Winding(ComplexPhaseSlope.Controls[0], 0.25);
            SlopeColorTests.Check(Math.Abs(controlPhase) < 1e-6 && Math.Abs(controlSlope) < 1e-6,
                "A nonzero control point has no phase or slope-hue turns.");

            var s = ComplexPhaseSlope.Controls[1];
            const double h = 1e-5;
            double ds = (ZetaSwitchExperiment.Evaluate(s + h) / ZetaSwitchExperiment.Evaluate(s - h)).Phase / (2 * h);
            double dt = (ZetaSwitchExperiment.Evaluate(s + Complex.ImaginaryOne * h)
                / ZetaSwitchExperiment.Evaluate(s - Complex.ImaginaryOne * h)).Phase / (2 * h);
            SlopeColorTests.Check(ComplexPhaseSlope.IsophaseColor(s)?.ToArgb()
                == ComplexPhaseSlope.ColorForSlope(-ds / dt)?.ToArgb(),
                "The isophase color matches a finite-difference phase gradient on the plotted axes.");
            SlopeColorTests.Check(ComplexPhaseSlope.ColorForSlope(Math.PI)?.ToArgb()
                == SlopeColor.FromScreenTangent(1 / ComplexPhaseSlope.SigmaPerPixel,
                    -Math.PI / ComplexPhaseSlope.TPerPixel)?.ToArgb()
                && ComplexPhaseSlope.ColorForSlope(-Math.PI)?.ToArgb()
                != ComplexPhaseSlope.ColorForSlope(Math.PI)?.ToArgb(),
                "The positive and negative pi references use the plotted axis scales.");
        }
    }
}
