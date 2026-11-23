# Graph2 for Windows

The WinForms app includes the graphing window, prime-phase experiments, and
Riemann zeta visualizations from [Graphics](https://github.com/UserLevelUp/Graphics)
at commit `dd41a2377a831490bcd20b6c3799097549e2ce5b`. The original MIT
license is in `main.app.windows.license.txt`.

Open `main.app.windows.solution.slnx` in Visual Studio with the .NET desktop
development workload, or run from the repository root with the .NET 10 SDK:

```powershell
dotnet run --project .\windows-app\main.app.windows.winforms.csproj
```

Add `-- --prime-lab`, `-- --prime-quadrant-lab`, `-- --zero-lab`,
`-- --switch-lab`, `-- --continuation-lab`, or `-- --critical-line-lab`
to open a specific lab.

## Critical-line output scaling

The **Critical line slopes** lab plots the real projection
`F(t) = Re(exp(i*theta(t)) * (zeta(1/2 + i*t) + c))`, with `c` set to 0,
1, or pi. **Compare F/2 and 2F** overlays all three output scales on the
same axes and adds separate slope-color strips. The first detected `F=1`
crossing is marked on each curve: `F/2=0.5` and `2F=2` there. Scaling the
output by a nonzero constant does not change the `F=0` crossings or
turning points; it can change slope colors on fixed axes.

The critical-line `1/2` is the real part of the input, not a required
output value. `F=1` need not mean `zeta=1`, and for nonzero `c`, `F=0`
need not mean `zeta+c=0`. These scans use floating-point values and are
not certified counts or a proof of the Riemann hypothesis.

To export the comparison without opening the window:

```powershell
dotnet run --project .\windows-app\main.app.windows.winforms.csproj -c Release -- --critical-line comparison.png 10 50 true 0 true
```

The final arguments select the height range, derivative overlay, offset
`c`, and output-scale comparison, respectively. The export writes a PNG
and a text report.

Enable **Mark primes on t-axis** to add labeled dotted guides at prime
integer heights in the visible range. For exports, append `true` after the
output-scale comparison argument. The guides are visual references, not
zeta zeros or evidence of a prime alignment.

## Main graph colors

The **Graph** button plots the historical demo curve, not the Riemann zeta
function. Its screen offsets and color rule are:

```text
S(u) = CopySign(Sqrt(Abs(u)), u)
X(t) = 42 * S(zoom * t * Cos(t))
Y(t) = 42 * S(zoom * t * Sin(t))
angle = Atan2(-Y'(t), X'(t)) folded into [0, pi)
hue = 360 * angle / pi
```

At each parameter sample (spaced one unit apart), color uses the analytic
tangent before pixel rounding, with screen Y inverted so that upward is
positive. Horizontal is red, rising passes through yellow and green, vertical
is cyan, and falling passes through blue and violet. A zero or numerically
unavailable direction is gray. Where a component crosses zero, its limiting
tangent is used; at the demo's origin that tangent is horizontal.

Opposite directions have the same color, so this palette does not encode
orientation or winding. The palette has at most 1,530 distinct 8-bit RGB
colors, and points can overwrite one another; the picture is not an exact
numerical record. Visible points are retained when the graph window repaints or
resizes; each graph run keeps its original pixel origin rather than recentering
on resize. The calculations use floating-point arithmetic, not certified error
bounds. The separate zeta labs retain their existing phase/quadrant colors.
Neither display establishes a zero or proves the Riemann hypothesis.

Run the slope-color and demo-tangent checks with:

```powershell
dotnet run --project .\windows-app\tests\main.app.windows.graph.tests.csproj -c Release
```

Search the app source without including generated build files:

```powershell
recur tree main.app.windows -d .\windows-app
recur files 'main.app.windows.primes.**' -d .\windows-app --ext .cs
recur files 'main.app.windows.riemann.**' -d .\windows-app --ext .cs
```

For a repository-wide tree that includes the solution but excludes build
outputs, use `git ls-files | recur tree main --stdin`. The filenames use
`main.*` for discovery; existing `graph.*` trace IDs and export formats
are unchanged.
