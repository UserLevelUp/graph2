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

The **Zeta 3D surface** button opens the zeta geometry lab in your
default browser. The equivalent command is:

```powershell
dotnet run --project .\windows-app\main.app.windows.winforms.csproj -- --zeta-surface-lab
```

This lab uses browser WebGL for a filled spiral embedding of the whole critical
strip and the original `(Re(s), Im(s), Im(zeta(s)))` surface. A synchronized
colored input plane defaults to `x=Re(s)` with the critical line at `1/2`;
optional centered coordinates mark `u=Re(s)-1/2` at `-1/2,0,+1/2`. Optional views show
the actual lifted zeta trajectory and a prescribed outline cone. Every view
offers derivative hue, hue plus grayscale, and grayscale only. It is an external
browser view launched by Graph2, with a self-contained HTML artifact at
`research/zeta-surface/zeta-surface.html`. Follow
[`research/zeta-surface/README.md`](../research/zeta-surface/README.md) to generate
or update the data and viewer. Ordinary app builds do not require Python or the
generated HTML. When that HTML exists before the build, it is copied into the
output and publish directories. A missing artifact produces generation guidance
instead of attempting to install dependencies or compute data at launch.

The 3D lab colors by the gradient magnitude of `Im(zeta)`, independently of the
original graph window's directional slope hues. The `z = 0` intersection marks
`Im(zeta) = 0`; its separately marked numerical zeta zeros also require
`Re(zeta) = 0`.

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
