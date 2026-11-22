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
