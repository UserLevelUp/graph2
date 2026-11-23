using System;
using System.Drawing;
using System.Threading.Tasks;
using System.Windows.Forms;

namespace Graphics
{
    // defines: graph.riemann.critical_line.ui
    // consumes: graph.riemann.critical_line.model
    internal sealed class ZetaCriticalLineForm : Form
    {
        private readonly PictureBox picture = new PictureBox { Dock = DockStyle.Fill, SizeMode = PictureBoxSizeMode.Zoom, BackColor = Color.FromArgb(14, 19, 29) };
        private readonly NumericUpDown lower = Number(10);
        private readonly NumericUpDown upper = Number(50);
        private readonly ComboBox shift = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Width = 160 };
        private readonly CheckBox overlay = new CheckBox { Text = "Show F′ (first derivative) overlay", AutoSize = true, Margin = new Padding(12, 6, 3, 0) };
        private readonly CheckBox compareScales = new CheckBox { Text = "Compare F/2 and 2F", AutoSize = true, Margin = new Padding(12, 6, 3, 0) };
        private readonly CheckBox showPrimes = new CheckBox { Text = "Mark primes on t-axis", AutoSize = true, Margin = new Padding(12, 6, 3, 0) };
        private readonly Button save = new Button { Text = "Save image + report", AutoSize = true, Enabled = false };
        private readonly NumericUpDown lookupHeight = new NumericUpDown
        {
            Minimum = (decimal)ZetaCriticalLine.MinT, Maximum = (decimal)ZetaCriticalLine.MaxT,
            Value = 23, DecimalPlaces = 6, Increment = 1, Width = 90
        };
        private readonly Button findZero = new Button { Text = "Find nearest Z=0", AutoSize = true };
        private readonly Label lookupResult = new Label
        {
            Text = "Searches unshifted Z for sign crossings from t=10 to 100.",
            AutoSize = true, MaximumSize = new Size(650, 0), Margin = new Padding(12, 6, 3, 3)
        };
        private readonly Label status = new Label { Dock = DockStyle.Fill, AutoEllipsis = true, Padding = new Padding(10, 5, 10, 0) };
        private ZetaCriticalLine.Frame displayed;
        private int requestedVersion, displayedVersion = -1, lookupVersion;
        private bool rendering, settingPreset;

        public ZetaCriticalLineForm()
        {
            Text = "Zeta critical-line slope laboratory";
            StartPosition = FormStartPosition.CenterParent;
            ClientSize = new Size(1280, 860);
            MinimumSize = new Size(900, 620);
            Font = new Font("Segoe UI", 9);
            BackColor = Color.FromArgb(242, 245, 249);
            var layout = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 1, RowCount = 4 };
            layout.RowStyles.Add(new RowStyle(SizeType.AutoSize));
            layout.RowStyles.Add(new RowStyle(SizeType.AutoSize));
            layout.RowStyles.Add(new RowStyle(SizeType.Percent, 100));
            layout.RowStyles.Add(new RowStyle(SizeType.Absolute, 64));
            var controls = new FlowLayoutPanel { Dock = DockStyle.Fill, AutoSize = true, Padding = new Padding(8), WrapContents = true };
            void Label(string text) => controls.Controls.Add(new Label { Text = text, AutoSize = true, Margin = new Padding(7, 7, 2, 0) });
            Label("Height t from"); controls.Controls.Add(lower);
            Label("to"); controls.Controls.Add(upper);
            Label("Function"); shift.Items.AddRange(new object[] { "Z (no shift)", "ζ + 1", "ζ + π" });
            shift.SelectedIndex = 0; controls.Controls.Add(shift);
            controls.Controls.Add(overlay);
            controls.Controls.Add(compareScales);
            controls.Controls.Add(showPrimes);
            void Preset(string title, decimal min, decimal max)
            {
                var button = new Button { Text = title, AutoSize = true };
                button.Click += (_, __) => { settingPreset = true; lower.Value = min; upper.Value = max; settingPreset = false; RequestRender(); };
                controls.Controls.Add(button);
            }
            Preset("10–50", 10, 50); Preset("10–100", 10, 100); Preset("First zero", 12, 17);
            controls.Controls.Add(save);
            var lookup = new FlowLayoutPanel { Dock = DockStyle.Fill, AutoSize = true, Padding = new Padding(8, 0, 8, 4), WrapContents = true };
            lookup.Controls.Add(new Label { Text = "Input height t", AutoSize = true, Margin = new Padding(7, 7, 2, 0) });
            lookup.Controls.Add(lookupHeight);
            lookup.Controls.Add(findZero);
            lookup.Controls.Add(lookupResult);
            layout.Controls.Add(controls, 0, 0); layout.Controls.Add(lookup, 0, 1);
            layout.Controls.Add(picture, 0, 2); layout.Controls.Add(status, 0, 3);
            Controls.Add(layout);
            lower.ValueChanged += (_, __) => RequestRender(); upper.ValueChanged += (_, __) => RequestRender();
            shift.SelectedIndexChanged += (_, __) => RequestRender();
            overlay.CheckedChanged += (_, __) => RequestRender();
            compareScales.CheckedChanged += (_, __) => RequestRender();
            showPrimes.CheckedChanged += (_, __) => RequestRender();
            save.Click += (_, __) => SaveFrame();
            lookupHeight.TextChanged += (_, __) =>
            {
                lookupVersion++;
                lookupResult.Text = "Input changed; select Find nearest Z=0.";
            };
            findZero.Click += async (_, __) => await FindZeroAsync();
            Shown += (_, __) => RequestRender();
        }

        private static NumericUpDown Number(decimal value) => new NumericUpDown
        {
            Value = value, Minimum = (decimal)ZetaCriticalLine.MinT, Maximum = (decimal)ZetaCriticalLine.MaxT,
            DecimalPlaces = 1, Increment = 1, Width = 70
        };

        private void RequestRender()
        {
            if (settingPreset || IsDisposed || Disposing) return;
            requestedVersion++;
            save.Enabled = false;
            if (!rendering) _ = RenderAsync();
        }

        private async Task FindZeroAsync()
        {
            double height = (double)lookupHeight.Value;
            int version = ++lookupVersion;
            findZero.Enabled = false;
            lookupResult.Text = "Searching unshifted Z for sign crossings from t=10 to 100…";
            try
            {
                var match = await Task.Run(() => ZetaCriticalLine.FindNearestCrossing(height));
                if (IsDisposed || Disposing || version != lookupVersion) return;
                lookupResult.Text = FormattableString.Invariant(
                    $"Nearest unshifted Z sign crossing (10–100): ½ + {match.Height:F9}i; Δt={match.Height - height:+0.000000000;-0.000000000;0.000000000}; Z′={match.Slope:+0.000000;-0.000000;0.000000}.");
            }
            catch (Exception error)
            {
                if (!IsDisposed && !Disposing && version == lookupVersion)
                    lookupResult.Text = "Unable to find a zero crossing: " + error.Message;
            }
            finally
            {
                if (!IsDisposed && !Disposing) findZero.Enabled = true;
            }
        }

        private async Task RenderAsync()
        {
            rendering = true;
            try
            {
                while (!IsDisposed && !Disposing && displayedVersion != requestedVersion)
                {
                    int version = requestedVersion;
                    double min = (double)lower.Value, max = (double)upper.Value;
                    bool show = overlay.Checked;
                    bool compare = compareScales.Checked;
                    bool primes = showPrimes.Checked;
                    double offset = shift.SelectedIndex switch { 1 => 1, 2 => Math.PI, _ => 0 };
                    if (max <= min) { status.Text = "Choose an upper height greater than the lower height."; return; }
                    status.Text = "Scanning selected function and its derivative along σ = ½…";
                    var frame = await Task.Run(() => ZetaCriticalLine.Compute(min, max, show, offset, compare, primes));
                    if (IsDisposed || Disposing) { frame.Dispose(); return; }
                    if (version != requestedVersion) { frame.Dispose(); continue; }
                    var old = displayed;
                    displayed = frame;
                    picture.Image = frame.Image;
                    old?.Dispose();
                    displayedVersion = version;
                    string[] lines = frame.Report.Split('\n');
                    status.Text = lines[0] + "\n" + lines[1];
                }
            }
            catch (Exception error)
            {
                if (!IsDisposed && !Disposing) status.Text = "Unable to render: " + error.Message;
            }
            finally
            {
                rendering = false;
                if (!IsDisposed && !Disposing) save.Enabled = displayed != null && displayedVersion == requestedVersion;
            }
        }

        private void SaveFrame()
        {
            if (rendering || displayed == null || displayedVersion != requestedVersion) return;
            using var dialog = new SaveFileDialog { Title = "Save critical-line image and report", Filter = "PNG image (*.png)|*.png", FileName = "critical-line.png", DefaultExt = "png", AddExtension = true, RestoreDirectory = true };
            if (dialog.ShowDialog(this) != DialogResult.OK) return;
            try
            {
                ZetaCriticalLine.Export(dialog.FileName, displayed);
                status.Text = "Saved PNG and text report: " + dialog.FileName;
            }
            catch (Exception error) { MessageBox.Show(this, error.Message, "Save critical-line view", MessageBoxButtons.OK, MessageBoxIcon.Error); }
        }

        protected override void Dispose(bool disposing)
        {
            if (disposing) { picture.Image = null; displayed?.Dispose(); displayed = null; }
            base.Dispose(disposing);
        }
    }
}
