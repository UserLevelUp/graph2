// recur-trace-v1
// consumer: graph.riemann.surface.viewer
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Windows.Forms;

namespace Graphics
{
    /// <summary>Opens the generated WebGL lab in the system's HTML application.</summary>
    internal static class ZetaSurfaceLauncher
    {
        private static readonly string RelativeHtml = Path.Combine("research", "zeta-surface", "zeta-surface.html");

        public static bool Open(IWin32Window owner = null)
        {
            string html = FindHtml();
            if (html == null)
            {
                return Report(owner,
                    "The 3D zeta lab has not been generated or copied into this build.\n\n" +
                    "Generate research/zeta-surface/zeta-surface.html using the instructions in " +
                    "research/zeta-surface/README.md, then rebuild Graph2. " +
                    "You can also run Graph2 from the repository after generation.\n\n" +
                    "The lab opens in your default browser; it needs WebGL support.");
            }

            try
            {
                Process.Start(new ProcessStartInfo(html) { UseShellExecute = true });
                return true;
            }
            catch (Exception error) when (error is System.ComponentModel.Win32Exception ||
                error is InvalidOperationException || error is IOException || error is UnauthorizedAccessException)
            {
                return Report(owner, "Could not open the 3D zeta lab. Open this file in a WebGL-capable browser:\n\n" +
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
