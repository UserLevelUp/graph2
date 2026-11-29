// consumer: graph.riemann.surface.viewer
// consumer: graph.riemann.video.app.presets
// defines: graph.riemann.video.app.embedded
// publish: graph.riemann.video.app.embedded
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Text.Json;
using System.Threading.Tasks;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

namespace Graphics
{
    /// <summary>The scientific lab stays in a native Graph2 window, including popup links.</summary>
    internal sealed partial class ZetaSurfaceViewer : Form
    {
        private readonly WebView2 web = new WebView2 { Dock = DockStyle.Fill };
        private readonly ToolStripStatusLabel state = new ToolStripStatusLabel("Starting the embedded zeta lab…");
        private readonly string initialUrl;
        private readonly string smokePath;
        private readonly List<object> navigationEvidence = new List<object>();
        private bool initialized, smokeStarted, domContentLoaded;
        private string localHtml;

        public ZetaSurfaceViewer(string preset = null, string targetUrl = null, string smokePath = null)
        {
            Text = "Graph2 · Zeta 3D surface";
            StartPosition = FormStartPosition.CenterScreen;
            AutoScaleMode = AutoScaleMode.Dpi;
            ClientSize = new Size(1380, 920);
            MinimumSize = new Size(900, 620);
            this.smokePath = smokePath == null ? null : Path.GetFullPath(smokePath);
            localHtml = ZetaSurfaceLauncher.FindHtml();
            initialUrl = targetUrl ?? (localHtml == null ? null : preset == null ? new Uri(localHtml).AbsoluteUri : ZetaSurfaceLauncher.TourUrl(localHtml, preset));
            var bar = new ToolStrip { GripStyle = ToolStripGripStyle.Hidden, Dock = DockStyle.Top };
            void Add(string caption, EventHandler click) { var button = new ToolStripButton(caption); button.Click += click; bar.Items.Add(button); }
            Add("Zeta ribbon", async (_, _) => await OpenPresetAsync("output"));
            Add("Raw scale", async (_, _) => await OpenPresetAsync("raw"));
            Add("Inspect zero", async (_, _) => await OpenPresetAsync("zeros"));
            Add("Primes", async (_, _) => await OpenPresetAsync("primes"));
            Add("Evidence", async (_, _) => await OpenPresetAsync("evidence"));
            bar.Items.Add(new ToolStripSeparator());
            Add("Back", (_, _) => { if (web.CanGoBack) web.GoBack(); });
            Add("Reload", (_, _) => { if (initialized) web.Reload(); });
            var status = new StatusStrip(); status.Items.Add(state);
            Controls.Add(web); Controls.Add(bar); Controls.Add(status);
            Shown += async (_, _) => await InitializeAsync();
            FormClosed += (_, _) => web.Dispose();
        }

        private async Task InitializeAsync()
        {
            try
            {
                if (initialUrl == null) throw new FileNotFoundException("The packaged zeta lab is missing. Generate research/zeta-surface/zeta-surface.html, then rebuild Graph2.");
                string userData = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "UserLevelUp", "Graph2", "WebView2");
                var environment = await CoreWebView2Environment.CreateAsync(userDataFolder: userData);
                await web.EnsureCoreWebView2Async(environment);
                initialized = true;
                web.CoreWebView2.Settings.IsStatusBarEnabled = false;
                web.CoreWebView2.Settings.AreDefaultContextMenusEnabled = true;
                web.CoreWebView2.NewWindowRequested += (_, args) =>
                {
                    // Keep target=_blank links and window.open inside this app too.
                    args.Handled = true;
                    NavigateInsideApp(args.Uri);
                };
                web.CoreWebView2.NavigationStarting += (_, args) =>
                {
                    if (!AllowedUri(args.Uri)) { args.Cancel = true; state.Text = "This link type is not supported inside Graph2."; }
                    else state.Text = "Loading in Graph2…";
                };
                web.CoreWebView2.DOMContentLoaded += (_, args) =>
                {
                    domContentLoaded = true;
                    navigationEvidence.Add(new { kind = "DOMContentLoaded", navigationId = args.NavigationId, source = web.Source?.AbsoluteUri });
                };
                web.CoreWebView2.NavigationCompleted += async (_, args) =>
                {
                    state.Text = args.IsSuccess ? "Graph2 embedded view · drag to orbit, hover for values" : "Could not load this view: " + args.WebErrorStatus;
                    navigationEvidence.Add(new { kind = "NavigationCompleted", success = args.IsSuccess, error = args.WebErrorStatus.ToString(), source = web.Source?.AbsoluteUri });
                    if (this.smokePath != null && !smokeStarted)
                    {
                        smokeStarted = true;
                        await RunSmokeAsync(args.IsSuccess);
                    }
                };
                NavigateInsideApp(initialUrl);
            }
            catch (Exception error)
            {
                state.Text = "The embedded viewer could not start.";
                if (this.smokePath != null) { WriteSmokeFailure(error); Close(); }
                else
                {
                    web.Visible = false;
                    Controls.Add(new Label { Dock = DockStyle.Fill, Padding = new Padding(30), AutoSize = false,
                        Text = "The Graph2 embedded viewer could not start.\n\n" + error.Message +
                        "\n\nGraph2 uses the Microsoft Edge WebView2 Runtime. Install or repair that runtime, then reopen this window." });
                }
            }
        }

        private static bool AllowedUri(string value) => Uri.TryCreate(value, UriKind.Absolute, out Uri uri) &&
            (uri.IsFile || uri.Scheme == Uri.UriSchemeHttps || value == "about:blank");

        private void NavigateInsideApp(string url)
        {
            if (initialized && AllowedUri(url)) web.CoreWebView2.Navigate(url);
        }

        internal async Task OpenPresetAsync(string preset)
        {
            if (!initialized || localHtml == null || Array.IndexOf(ZetaSurfaceLauncher.TourPresets, preset) < 0) return;
            string current = web.Source?.AbsoluteUri ?? "";
            string local = new Uri(localHtml).AbsoluteUri;
            if (current.Split('#')[0].Equals(local, StringComparison.OrdinalIgnoreCase))
            {
                // Presets operate on the application's own locally generated page.
                string value = JsonSerializer.Serialize(preset);
                await web.ExecuteScriptAsync($"if(typeof requestZetaTourPreset==='function'){{history.replaceState(null,'','#tour='+{value});requestZetaTourPreset({value});}}");
            }
            else NavigateInsideApp(ZetaSurfaceLauncher.TourUrl(localHtml, preset));
        }
    }
}
