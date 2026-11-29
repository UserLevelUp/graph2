# defines: graph.riemann.video.app.release
# consumer: graph.riemann.video.app.embedded.runtime
# publish: graph.riemann.video.app.release.verification
[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$taskRepo = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$taskStamp = [DateTime]::UtcNow.ToString('yyyyMMddTHHmmssfffZ')
$taskRun = Join-Path $taskRepo ".artifacts/releases/$taskStamp"
$taskPackage = Join-Path $taskRun 'Graph2-v1.2.0-win-x64'
$taskReceipt = Join-Path $PSScriptRoot 'main.app.windows.zeta.release'
$taskConfigPath = Join-Path $taskRepo 'windows-app/zeta-video-link.json'
$taskConfig = Get-Content -LiteralPath $taskConfigPath -Raw | ConvertFrom-Json
$taskUrl = [Uri]$taskConfig.videoUrl
if ($taskUrl.Scheme -ne 'https' -or $taskUrl.Host -notin @('youtube.com', 'www.youtube.com', 'youtu.be')) {
    throw 'The package requires the actual assigned HTTPS YouTube URL.'
}
New-Item -ItemType Directory -Path $taskPackage | Out-Null
Push-Location $taskRepo
try {
    $taskCommit = (& git rev-parse HEAD).Trim()
    $taskDirty = [bool](& git status --porcelain)
    & dotnet publish windows-app/main.app.windows.winforms.csproj -c Release -r win-x64 --self-contained false -p:PublishSingleFile=false -o $taskPackage *> "$taskReceipt.build.log"
    if ($LASTEXITCODE -ne 0) { throw "dotnet publish failed; see $taskReceipt.build.log" }
} finally { Pop-Location }

Copy-Item -LiteralPath (Join-Path $taskRepo 'windows-app/main.app.windows.license.txt') -Destination (Join-Path $taskPackage 'LICENSE.txt')
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'licenses') -Destination (Join-Path $taskPackage 'licenses') -Recurse
$taskPackageReadme = @"
Graph2 1.2.0 — Windows x64

Extract the entire ZIP, then run Graph2.exe. Select 'Zeta 3D surface' or
'Zeta video tour'. Graph views remain inside the native Windows app.

Required: .NET 10 Windows Desktop Runtime x64 and Microsoft Edge WebView2 Runtime.
The package is framework-dependent; it does not bundle those system runtimes.
No Python or Julia is required for the bundled graph. Keep all DLLs, the JSON
configuration and the research folder together. The scientific graph and help
are local; YouTube and GitHub require network access.

Presets: Graph2.exe --zeta-surface-lab output
         Graph2.exe --zeta-surface-lab zeros
Tour:    Graph2.exe --zeta-video-tour

Public source: https://github.com/UserLevelUp/graph2
Video URL: $($taskConfig.videoUrl)
Source base commit: $taskCommit
Working-tree changes at build: $taskDirty
Exact packaged files are fingerprinted in release-manifest.json.

The numerical visualization is exploratory. Its finite floating-point checks
are not a new proof of RH or a primality algorithm. The Evidence view and
research/zeta-surface/guided-video-help.html explain the scope and prior work.

Graph2 license: LICENSE.txt. WebView2 and Plotly notices: licenses/.
No scientific source data have been changed for this package.
"@
[IO.File]::WriteAllText((Join-Path $taskPackage 'README.txt'), $taskPackageReadme, [Text.UTF8Encoding]::new($false))

$taskMappings = @(
    @('windows-app/zeta-video-link.json', 'zeta-video-link.json'),
    @('research/zeta-surface/zeta-surface.html', 'research/zeta-surface/zeta-surface.html'),
    @('research/zeta-surface/guided-video-help.html', 'research/zeta-surface/guided-video-help.html')
)
$taskAssetChecks = foreach ($pair in $taskMappings) {
    $sourceHash = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $taskRepo $pair[0])).Hash.ToLowerInvariant()
    $packageHash = (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $taskPackage $pair[1])).Hash.ToLowerInvariant()
    if ($sourceHash -ne $packageHash) { throw "Package asset mismatch: $($pair[1])" }
    [ordered]@{path=$pair[1]; sha256=$packageHash; sourceMatches=$true}
}
$taskExe = Join-Path $taskPackage 'Graph2.exe'
function Invoke-Graph2Receipt([string]$mode, [string]$path, [int]$timeoutMilliseconds) {
    $process = Start-Process -FilePath $taskExe -ArgumentList @($mode, ('"' + $path + '"')) -WorkingDirectory $taskPackage -WindowStyle Hidden -PassThru
    if (-not $process.WaitForExit($timeoutMilliseconds)) {
        $process.Kill()
        throw "Owned Graph2 test exceeded its timeout: $mode"
    }
    if ($process.ExitCode -ne 0) { throw "Graph2 test failed: $mode (exit $($process.ExitCode))" }
    if (-not (Test-Path -LiteralPath $path)) { throw "Missing Graph2 receipt: $path" }
}
Invoke-Graph2Receipt '--zeta-tour-info' "$taskReceipt.build-info.json" 30000
$taskInfo = Get-Content -LiteralPath "$taskReceipt.build-info.json" -Raw | ConvertFrom-Json
if (-not $taskInfo.htmlExists -or $taskInfo.opensExternalBrowser -or $taskInfo.videoUrl -ne $taskConfig.videoUrl) {
    throw 'Release app discovery, host or video URL check failed.'
}
Invoke-Graph2Receipt '--zeta-viewer-smoke' "$taskReceipt.runtime.json" 180000
$taskRuntime = Get-Content -LiteralPath "$taskReceipt.runtime.json" -Raw | ConvertFrom-Json
if (-not $taskRuntime.passed -or -not $taskRuntime.domContentLoaded -or $taskRuntime.checks.Count -ne 5) {
    throw 'Embedded release runtime check failed.'
}

$taskUnexpected = @(Get-ChildItem -LiteralPath $taskPackage -Recurse -File | Where-Object { $_.Extension -in @('.mp4','.mp3','.wav','.mov','.cs','.py','.jl','.log','.pdb') })
if ($taskUnexpected.Count) { throw ('Unexpected raw media/source/logs in release: ' + ($taskUnexpected.Name -join ', ')) }
$taskFiles = @(Get-ChildItem -LiteralPath $taskPackage -Recurse -File | Sort-Object FullName | ForEach-Object {
    [ordered]@{path=$_.FullName.Substring($taskPackage.Length+1).Replace('\','/'); bytes=$_.Length; sha256=(Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()}
})
$taskManifest = [ordered]@{
    traceId='graph.riemann.video.app.release'; createdUtc=[DateTime]::UtcNow.ToString('o'); version='1.2.0'; runtimeIdentifier='win-x64'; selfContained=$false;
    sourceRepository='https://github.com/UserLevelUp/graph2'; sourceBaseCommit=$taskCommit; sourceWorkingTreeDirty=$taskDirty;
    videoUrl=$taskConfig.videoUrl; videoPublicationStatus='verified separately by coordinator';
    requirements=@('.NET 10 Windows Desktop Runtime x64','Microsoft Edge WebView2 Runtime');
    files=$taskFiles; manifestSelfHashExcluded=$true
}
$taskManifest | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $taskPackage 'release-manifest.json') -Encoding UTF8
$taskZip = Join-Path $taskRun 'Graph2-v1.2.0-win-x64.zip'
Compress-Archive -LiteralPath $taskPackage -DestinationPath $taskZip -CompressionLevel Optimal
$taskZipHash = (Get-FileHash -LiteralPath $taskZip -Algorithm SHA256).Hash.ToLowerInvariant()
"$taskZipHash  Graph2-v1.2.0-win-x64.zip" | Set-Content -LiteralPath "$taskZip.sha256" -Encoding ASCII
$taskResult = [ordered]@{
    traceId='graph.riemann.video.app.release.verification'; createdUtc=[DateTime]::UtcNow.ToString('o'); passed=$true;
    version=$taskInfo.buildVersion; sourceBaseCommit=$taskCommit; sourceWorkingTreeDirty=$taskDirty;
    packageDirectory=$taskPackage; executable=$taskExe; zip=$taskZip; zipBytes=(Get-Item -LiteralPath $taskZip).Length; zipSha256=$taskZipHash;
    videoUrl=$taskInfo.videoUrl; videoPublicationStatus='verified separately by coordinator'; opensExternalBrowser=$taskInfo.opensExternalBrowser;
    assetChecks=$taskAssetChecks; embeddedRuntimeVersion=$taskRuntime.runtimeVersion; presetsPassed=$taskRuntime.checks.Count;
    runtimeReceipt='main.app.windows.zeta.release.runtime.json'; runtimeReceiptSha256=(Get-FileHash -LiteralPath "$taskReceipt.runtime.json" -Algorithm SHA256).Hash.ToLowerInvariant();
    manifestSha256=(Get-FileHash -LiteralPath (Join-Path $taskPackage 'release-manifest.json') -Algorithm SHA256).Hash.ToLowerInvariant();
    noSeparateRawMediaSourceOrLogs=$true; publishedRelease=$false;
    limitations=@('Framework-dependent; external .NET Desktop and WebView2 runtimes required','App-owned embedded DOM/preset integration test; manual native button activation was not verified','Existing self-contained viewer retains its embedded scientific rotating assets','Configuring the assigned URL does not verify video publication')
}
$taskResult | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath "$taskReceipt.json" -Encoding UTF8
$taskResult | ConvertTo-Json -Depth 8
