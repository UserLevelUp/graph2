// consumer: graph.riemann.video.app.embedded
// publish: graph.riemann.video.app.embedded.runtime
// Application-owned integration check; tests the packaged local document only.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Text.Json;
using System.Threading.Tasks;
using Microsoft.Web.WebView2.Core;

namespace Graphics
{
    internal sealed partial class ZetaSurfaceViewer
    {
        private async Task<JsonElement> ScriptValueAsync(string script)
        {
            string result = await web.ExecuteScriptAsync(script);
            using var value = JsonDocument.Parse(result);
            return value.RootElement.Clone();
        }

        private async Task WaitForScriptAsync(string condition)
        {
            var timer = Stopwatch.StartNew();
            while (timer.Elapsed < TimeSpan.FromSeconds(90))
            {
                if (IsDisposed) throw new InvalidOperationException("Viewer closed during runtime check.");
                var result = await ScriptValueAsync(condition);
                if (result.ValueKind == JsonValueKind.True) return;
                await Task.Delay(200);
            }
            throw new TimeoutException("Timed out waiting for embedded zeta rendering: " + condition);
        }

        private async Task RunSmokeAsync(bool navigationSucceeded)
        {
            try
            {
                if (!navigationSucceeded) throw new InvalidOperationException("Initial navigation failed.");
                await WaitForScriptAsync("typeof ready!=='undefined' && ready && !busy && !!document.getElementById('tourEvidence')");
                var checks = new List<JsonElement>();
                foreach (string preset in ZetaSurfaceLauncher.TourPresets)
                {
                    string encoded = JsonSerializer.Serialize(preset);
                    await web.ExecuteScriptAsync($"window.__graphSmokeComplete=false;requestZetaTourPreset({encoded}).then(()=>window.__graphSmokeComplete=true);");
                    await WaitForScriptAsync("window.__graphSmokeComplete===true && !busy");
                    var snapshot = await ScriptValueAsync($"({{preset:{encoded},mode:el('viewMode').value,scale:el('radialScale').value,focus:el('outputFocus').value,window:el('window').value,neighbors:el('outputNeighbors').checked,primeOpen:el('primeDialog').open,evidenceOpen:el('tourEvidence').open,pairs:el('primePairs').value,primeScale:el('primeScale').value,plotCanvasCount:document.querySelectorAll('#plot canvas').length,plotVisible:el('plot').clientHeight>0,status:el('status').textContent}})");
                    if (snapshot.GetProperty("mode").GetString() != "output" || snapshot.GetProperty("plotCanvasCount").GetInt32() < 1 || !snapshot.GetProperty("plotVisible").GetBoolean())
                        throw new InvalidOperationException("Embedded output graph did not render for " + preset);
                    if (preset == "zeros" && (snapshot.GetProperty("focus").GetString() != "0" || snapshot.GetProperty("scale").GetString() != "raw" || !snapshot.GetProperty("neighbors").GetBoolean()))
                        throw new InvalidOperationException("Zero preset failed.");
                    if (preset == "primes" && (!snapshot.GetProperty("primeOpen").GetBoolean() || snapshot.GetProperty("pairs").GetString() != "29" || snapshot.GetProperty("primeScale").GetString() != "error"))
                        throw new InvalidOperationException("Prime comparison preset failed.");
                    if (preset == "evidence" && !snapshot.GetProperty("evidenceOpen").GetBoolean()) throw new InvalidOperationException("Evidence preset failed.");
                    checks.Add(snapshot);
                }
                await web.ExecuteScriptAsync("el('tourEvidence').close();window.__graphSmokeComplete=false;requestZetaTourPreset('output').then(()=>window.__graphSmokeComplete=true);");
                await WaitForScriptAsync("window.__graphSmokeComplete===true && !busy");
                string preview = Path.ChangeExtension(smokePath, ".png");
                Directory.CreateDirectory(Path.GetDirectoryName(smokePath));
                using (var stream = File.Create(preview)) await web.CoreWebView2.CapturePreviewAsync(CoreWebView2CapturePreviewImageFormat.Png, stream);
                File.WriteAllText(smokePath, JsonSerializer.Serialize(new {
                    traceId = "graph.riemann.video.app.embedded.runtime", passed = true,
                    host = "Native Graph2 WinForms WebView2", buildVersion = ZetaVideoTourForm.BuildVersion,
                    runtimeVersion = web.CoreWebView2.Environment.BrowserVersionString,
                    domContentLoaded, navigationEvidence, localHtml, checks, preview,
                    scope = "Actual packaged-page navigation, WebGL canvas and five preset DOM states in the embedded runtime. Human/CUA input and appearance checks are separate."
                }, new JsonSerializerOptions { WriteIndented = true }));
            }
            catch (Exception error) { WriteSmokeFailure(error); }
            finally { Close(); }
        }

        private void WriteSmokeFailure(Exception error)
        {
            Directory.CreateDirectory(Path.GetDirectoryName(smokePath));
            File.WriteAllText(smokePath, JsonSerializer.Serialize(new {
                traceId = "graph.riemann.video.app.embedded.runtime", passed = false,
                error = error.ToString(), domContentLoaded, navigationEvidence,
                buildVersion = ZetaVideoTourForm.BuildVersion
            }, new JsonSerializerOptions { WriteIndented = true }));
            Environment.ExitCode = 1;
        }
    }
}
