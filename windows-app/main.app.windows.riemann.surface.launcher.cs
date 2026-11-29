// recur-trace-v1
// consumer: graph.riemann.surface.viewer
// consumer: graph.riemann.video.app.embedded
using System;
using System.Collections.Generic;
using System.IO;
using System.Windows.Forms;

namespace Graphics
{
    /// <summary>Opens the generated WebGL lab inside a Graph2 window.</summary>
    internal static class ZetaSurfaceLauncher
    {
        private static readonly string RelativeHtml = Path.Combine("research", "zeta-surface", "zeta-surface.html");

        internal static readonly string[] TourPresets = { "output", "raw", "zeros", "primes", "evidence" };

        internal static string TourUrl(string html, string preset)
        {
            if (Array.IndexOf(TourPresets, preset) < 0) throw new ArgumentException("Unknown zeta tour view.", nameof(preset));
            return new Uri(Path.GetFullPath(html)).AbsoluteUri + "#tour=" + preset;
        }

        public static bool Open(IWin32Window owner = null, string preset = null)
        {
            string html = FindHtml();
            if (html == null)
            {
                return Report(owner,
                    "The 3D zeta lab has not been generated or copied into this build.\n\n" +
                    "Generate research/zeta-surface/zeta-surface.html using the instructions in " +
                    "research/zeta-surface/README.md, then rebuild Graph2. " +
                    "You can also run Graph2 from the repository after generation.\n\n" +
                    "The lab opens inside Graph2 using the Microsoft WebView2 Runtime.");
            }

            try
            {
                var viewer = new ZetaSurfaceViewer(preset: preset);
                if (owner is Form parent) viewer.Show(parent); else viewer.Show();
                return true;
            }
            catch (Exception error) when (error is System.ComponentModel.Win32Exception ||
                error is InvalidOperationException || error is IOException || error is UnauthorizedAccessException)
            {
                return Report(owner, "Could not open the embedded 3D zeta lab:\n\n" +
                    html + "\n\n" + error.Message);
            }
        }

        internal static string FindHtml()
        {
            // Packaged output comes first; ancestor search also supports .artifacts builds.
            var visited = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            foreach (string start in new[] { AppContext.BaseDirectory, Environment.CurrentDirectory })
            {
                for (var directory = new DirectoryInfo(start); directory != null; directory = directory.Parent)
                {
                    if (!visited.Add(directory.FullName)) continue;
                    string candidate = Path.Combine(directory.FullName, RelativeHtml);
                    if (File.Exists(candidate)) return candidate;
                }
            }
            return null;
        }

        private static bool Report(IWin32Window owner, string message)
        {
            Console.Error.WriteLine(message);
            MessageBox.Show(owner, message, "Zeta 3D surface", MessageBoxButtons.OK, MessageBoxIcon.Information);
            return false;
        }
    }
}
