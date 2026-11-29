// consumer: graph.riemann.surface.viewer
// consumer: graph.riemann.video.math.audit
// publish: graph.riemann.video.app
using System;
using System.Collections.Generic;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text.Json;
using System.Windows.Forms;

namespace Graphics
{
    internal sealed class ZetaVideoTourForm : Form
    {
        internal static string BuildVersion => typeof(ZetaVideoTourForm).Assembly
            .GetCustomAttribute<AssemblyInformationalVersionAttribute>()?.InformationalVersion
            ?? Application.ProductVersion;

        internal static string ConfigPath => Path.Combine(AppContext.BaseDirectory, "zeta-video-link.json");

        internal static string VideoUrl()
        {
            try
            {
                using var config = JsonDocument.Parse(File.ReadAllText(ConfigPath));
                string value = config.RootElement.GetProperty("videoUrl").GetString();
                if (Uri.TryCreate(value, UriKind.Absolute, out Uri url) && url.Scheme == Uri.UriSchemeHttps &&
                    new[] { "youtube.com", "www.youtube.com", "youtu.be" }.Contains(url.Host, StringComparer.OrdinalIgnoreCase))
                    return url.AbsoluteUri;
            }
            catch (Exception error) when (error is IOException || error is UnauthorizedAccessException ||
                error is JsonException || error is InvalidOperationException || error is KeyNotFoundException) { }
            return null;
        }

        public ZetaVideoTourForm()
        {
            Text = "Graph2 · Zeta video tour";
            StartPosition = FormStartPosition.CenterParent;
            AutoScaleMode = AutoScaleMode.Dpi;
            ClientSize = new Size(760, 670);
            MinimumSize = new Size(620, 540);
            Font = new Font("Segoe UI", 10);
            var panel = new FlowLayoutPanel { Dock = DockStyle.Fill, FlowDirection = FlowDirection.TopDown,
                WrapContents = false, AutoScroll = true, Padding = new Padding(24) };
            Controls.Add(panel);
            void Label(string message, bool heading = false)
            {
                panel.Controls.Add(new Label { Text = message, AutoSize = true, MaximumSize = new Size(680, 0),
                    Margin = new Padding(0, 0, 0, 14), Font = new Font(Font.FontFamily, heading ? 17 : 10, heading ? FontStyle.Bold : FontStyle.Regular) });
            }
            void Action(string caption, EventHandler click)
            {
                var button = new Button { Text = caption, AutoSize = true, MinimumSize = new Size(420, 38),
                    TextAlign = ContentAlignment.MiddleLeft, Margin = new Padding(0, 0, 0, 9) };
                button.Click += click;
                panel.Controls.Add(button);
            }
            Label("Explore the views from the video", true);
            Label("Each view opens the interactive lab inside Graph2. Drag to orbit, hover for values, and change the color or scale controls.");
            Action("1   Actual zeta ribbon · compressed radius", (_, _) => ZetaSurfaceLauncher.Open(this, "output"));
            Action("2   Compare the raw complex-output scale", (_, _) => ZetaSurfaceLauncher.Open(this, "raw"));
            Action("3   Inspect a zero and the critical-line neighborhood", (_, _) => ZetaSurfaceLauncher.Open(this, "zeros"));
            Action("4   Compare zero sums with prime-power jumps", (_, _) => ZetaSurfaceLauncher.Open(this, "primes"));
            Action("5   Read evidence, higher-height checks and limits", (_, _) => ZetaSurfaceLauncher.Open(this, "evidence"));
            string video = VideoUrl();
            var watch = new Button { Text = video == null ? "Video link available after publication" : "Watch the final video on YouTube",
                Enabled = video != null, AutoSize = true, MinimumSize = new Size(420, 38), TextAlign = ContentAlignment.MiddleLeft,
                Margin = new Padding(0, 5, 0, 14) };
            watch.Click += (_, _) => OpenInApp(video);
            panel.Controls.Add(watch);
            Label("Color measures the original |ζ′|. Axis crossings require both complex components to vanish. Numerical checks and the external RH theorem remain separate.");
            var source = new LinkLabel { Text = "Public project · github.com/UserLevelUp/graph2", AutoSize = true, Margin = new Padding(0, 0, 0, 12) };
            source.LinkClicked += (_, _) => OpenInApp("https://github.com/UserLevelUp/graph2");
            panel.Controls.Add(source);
            Label("Build " + BuildVersion);
        }

        private void OpenInApp(string url)
        {
            if (url == null) return;
            try { new ZetaSurfaceViewer(targetUrl: url).Show(this); }
            catch (Exception error) when (error is System.ComponentModel.Win32Exception || error is InvalidOperationException)
            { MessageBox.Show(this, error.Message, "Could not open link", MessageBoxButtons.OK, MessageBoxIcon.Information); }
        }

        internal static void ExportInfo(string path)
        {
            string html = ZetaSurfaceLauncher.FindHtml();
            File.WriteAllText(Path.GetFullPath(path), JsonSerializer.Serialize(new {
                traceId = "graph.riemann.video.app.verification", buildVersion = BuildVersion,
                host = "Graph2 native WinForms WebView2 window", opensExternalBrowser = false,
                html, htmlExists = html != null, videoConfig = ConfigPath, videoUrl = VideoUrl(),
                presets = ZetaSurfaceLauncher.TourPresets.Select(preset => new { preset,
                    url = html == null ? null : ZetaSurfaceLauncher.TourUrl(html, preset) })
            }, new JsonSerializerOptions { WriteIndented = true }));
        }
    }
}
