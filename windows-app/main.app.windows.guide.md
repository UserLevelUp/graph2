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
`-- --switch-lab`, or `-- --continuation-lab` to open a specific lab.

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
