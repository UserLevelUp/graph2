using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Data;
using System.Drawing;
using System.Drawing.Text;
using System.Linq;
using System.Text;
using System.Threading.Tasks;
using System.Windows.Forms;
using System.Buffers;
using System.Threading;
using Graphics.lib.enums;
using System.Runtime.CompilerServices;

namespace Graphics
{
    public partial class GraphForm : Form
    {
        public GraphForm()
        {
            InitializeComponent();
            Disposed += (sender, args) => graphSurface.Dispose();
            panel3.Controls.Add(new Label
            {
                Dock = DockStyle.Fill,
                AutoEllipsis = true,
                TextAlign = ContentAlignment.MiddleLeft,
                Text = "Demo, not zeta: flat red; rising yellow/green; vertical cyan; falling blue/violet; unavailable gray"
            });
            int spacing = Math.Max(6, btnGraph.Height / 3);
            int experimentsTop = txtZoom.Bottom + spacing;
            var zetaButtons = new FlowLayoutPanel
            {
                AccessibleName = "Experiments",
                Anchor = AnchorStyles.Top | AnchorStyles.Bottom | AnchorStyles.Left | AnchorStyles.Right,
                AutoScroll = true,
                FlowDirection = FlowDirection.TopDown,
                WrapContents = false,
                Location = new Point(btnGraph.Left, experimentsTop),
                Size = new Size(Math.Max(0, panel1.ClientSize.Width - 2 * btnGraph.Left),
                    Math.Max(0, btnClear.Top - experimentsTop - spacing))
            };
            var criticalLine = new Button { Text = "Critical line slopes", AutoSize = true, Margin = new Padding(0, 0, 0, spacing) };
            criticalLine.Click += (sender, args) => { using var lab = new ZetaCriticalLineForm(); lab.ShowDialog(this); };
            zetaButtons.Controls.Add(criticalLine);
            var experiment = new Button
            {
                Text = "Zeta experiment",
                AutoSize = true,
                Margin = new Padding(0, 0, 0, spacing)
            };
            experiment.Click += (sender, args) => ShowZetaExperiment(0);
            zetaButtons.Controls.Add(experiment);
            var contours = new Button { Text = "Zeta contours", AutoSize = true, Margin = Padding.Empty };
            contours.Click += (sender, args) => ShowZetaExperiment(1);
            zetaButtons.Controls.Add(contours);
            contours.Margin = new Padding(0, 0, 0, spacing);
            var origins = new Button { Text = "Local origins", AutoSize = true, Margin = Padding.Empty };
            origins.Click += (sender, args) => ShowZetaExperiment(2);
            zetaButtons.Controls.Add(origins);
            origins.Margin = new Padding(0, 0, 0, spacing);
            var primes = new Button { Text = "Prime color lab", AutoSize = true, Margin = Padding.Empty };
            primes.Click += (sender, args) => { using var lab = new PrimePhaseForm(); lab.ShowDialog(this); };
            zetaButtons.Controls.Add(primes);
            primes.Margin = new Padding(0, 0, 0, spacing);
            var zeros = new Button { Text = "Zero motion lab", AutoSize = true, Margin = Padding.Empty };
            zeros.Click += (sender, args) => { using var lab = new ZeroMotionForm(); lab.ShowDialog(this); };
            zetaButtons.Controls.Add(zeros);
            zeros.Margin = new Padding(0, 0, 0, spacing);
            var unitSwitch = new Button { Text = "Zeta switch lab", AutoSize = true, Margin = Padding.Empty };
            unitSwitch.Click += (sender, args) => { using var lab = new ZetaSwitchForm(); lab.ShowDialog(this); };
            zetaButtons.Controls.Add(unitSwitch);
            unitSwitch.Margin = new Padding(0, 0, 0, spacing);
            var continuation = new Button { Text = "Zeta continuation lab", AutoSize = true, Margin = Padding.Empty };
            continuation.Click += (sender, args) => { using var lab = new ZetaContinuationForm(); lab.ShowDialog(this); };
            zetaButtons.Controls.Add(continuation);
            panel1.Controls.Add(zetaButtons);
        }

        private void ShowZetaExperiment(int mode)
        {
            using var preview = new Form
            {
                Text = mode == 2 ? "Local origins" : mode == 1 ? "Zeta contours" : "Zeta experiment",
                StartPosition = FormStartPosition.CenterParent,
                ClientSize = mode == 2 ? new Size(888, 448) : mode == 1 ? new Size(856, 448) : new Size(996, 370)
            };
            var picture = new PictureBox { Dock = DockStyle.Fill, SizeMode = PictureBoxSizeMode.Zoom };
            preview.Controls.Add(picture);
            preview.Shown += async (sender, args) =>
            {
                try
                {
                    using var image = await Task.Run(() => mode switch
                    {
                        2 => ZetaOrigins.Render(out _),
                        1 => ZetaContours.Render(out _),
                        _ => ZetaExperiment.Render(out _)
                    });
                    if (!preview.IsDisposed)
                        picture.Image = new Bitmap(image);
                }
                catch (Exception error)
                {
                    if (!preview.IsDisposed)
                        MessageBox.Show(preview, error.Message, "Zeta experiment");
                }
            };
            preview.ShowDialog(this);
            picture.Image?.Dispose();
        }

        private void Form1_Load(object sender, EventArgs e)
        {
            this.txtZoom.Text = Math.E.ToString();
            this.toolStripStatusLabel2.Text = "Opaque";
            this.toolStripStatusLabel1.Text = "Not Graphing";
        }

        
        // private variables ... make this more extensible and functional and testable
        private ReadOnlySequence<Point> spts = new ReadOnlySequence<Point>();
        private List<Point> pts = new List<Point>();
        private readonly GraphSurface graphSurface = new();
        private int maxX = 1;
        private int maxY = 0;
        private int minX = 0;
        private int minY = 0;
        private int surfaceVersion;
        private GraphingState currentGraphingState = GraphingState.stopped;
        private bool closing;
        // flags
        private volatile bool runIt = false;
        private volatile bool breakOut = true;

        /// <summary>
        /// panel4_Paint ... change name to GraphicPaint or Layer Paint etc...
        /// </summary>
        /// <param name="sender"></param>
        /// <param name="e"></param>
        private void panel4_Paint(object sender, PaintEventArgs e)
        {
            int width = panel4.ClientSize.Width, height = panel4.ClientSize.Height;
            if (width <= 0 || height <= 0) return;
            graphSurface.EnsureSize(width, height, panel4.BackColor);
            graphSurface.Draw(e.Graphics);
        }

        protected override void OnFormClosing(FormClosingEventArgs e)
        {
            base.OnFormClosing(e);
            if (e.Cancel) return;
            closing = true;
            breakOut = true;
            runIt = true;
        }

        private void performFormula(double zoom, Point origin)
        {
            Point? previousPoint = null;
            Color previousColor = Color.Empty;
            int previousVersion = -1;

            // iterates over some plot or formula ... may need to change this to x, y, z etc...
            // needs to use smarter iteration and plots by placing in a thread or threads
            for (int x = 0; x < 1_500_000_000; x++)
            {
                if (this.breakOut) break;

                // while pause is pressed loop here waiting for it to be unpressed
                while (!this.runIt && !this.breakOut)
                    System.Threading.Thread.Sleep(100);
                if (this.breakOut) break;

                var sample = DemoGraph.Sample(x, zoom);
                if (sample.X < int.MinValue || sample.X > int.MaxValue - (double)origin.X ||
                    sample.Y < int.MinValue || sample.Y > int.MaxValue - (double)origin.Y)
                    throw new ArithmeticException("The graph exceeds the supported pixel coordinates. Reduce the zoom.");

                var pt = new Point((int)sample.X + origin.X, (int)sample.Y + origin.Y);
                var color = SlopeColor.FromScreenTangent(sample.TangentX, sample.TangentY) ?? Color.Gray;
                if (previousPoint == pt && previousColor.ToArgb() == color.ToArgb() &&
                    previousVersion == Volatile.Read(ref surfaceVersion)) continue;

                if (x % 2000 == 0)
                {
                    System.Threading.Thread.Sleep(100);
                }
                if (this.breakOut) break;

                bool plotted = false;
                int plottedVersion = -1;
                this.panel4.Invoke(new Action(() =>
                {
                    int width = panel4.ClientSize.Width, height = panel4.ClientSize.Height;
                    if (width <= 0 || height <= 0) return;
                    graphSurface.EnsureSize(width, height, panel4.BackColor);
                    graphSurface.Plot(pt, color);
                    panel4.Invalidate(new Rectangle(pt, new Size(2, 2)));
                    panel4.Update();
                    plottedVersion = surfaceVersion;
                    plotted = true;
                }));
                if (plotted)
                {
                    previousPoint = pt;
                    previousColor = color;
                    previousVersion = plottedVersion;
                    if (zoom == 0) break;
                }
            }

        }

        /// <summary>
        /// When graphing it fires an async task to plot a formula
        /// </summary>
        /// <param name="sender"></param>
        /// <param name="e"></param>
        private async void btnGraph_Click(object sender, EventArgs e)
        {
            if (this.currentGraphingState != GraphingState.stopped)
            {
                this.breakOut = true;
                this.runIt = true;
                btnPause.Text = "Pause";
                btnGraph.Text = "Stopping...";
                btnGraph.Enabled = false;
                return;
            }

            if (!double.TryParse(this.txtZoom.Text, out double zoom) || !double.IsFinite(zoom))
            {
                MessageBox.Show(this, "Enter a finite zoom value.", "Graphing error");
                return;
            }

            this.breakOut = false;
            this.runIt = true;
            this.currentGraphingState = GraphingState.graphing;
            this.toolStripStatusLabel1.Text = "Graphing";
            btnGraph.Text = "Stop Graphing";
            var origin = new Point(panel4.Width / 2, panel4.Height / 2);

            try
            {
                await Task.Run(() => performFormula(zoom, origin));
            }
            catch (ArithmeticException error)
            {
                if (!closing) MessageBox.Show(this, error.Message, "Graphing error");
            }
            catch (InvalidOperationException) when (closing)
            {
                // The drawing control can be disposed while the worker is stopping.
            }
            finally
            {
                if (!closing)
                {
                    this.currentGraphingState = GraphingState.stopped;
                    this.toolStripStatusLabel1.Text = "Stopped";
                    btnGraph.Text = "Graph";
                    btnGraph.Enabled = true;
                    btnPause.Text = "Pause";
                }
            }
        }

        private void txtZoom_KeyPress(object sender, KeyPressEventArgs e)
        {
            // used code from: https://stackoverflow.com/questions/19761487/how-to-make-a-textbox-accept-only-numbers-and-just-one-decimal-point-in-windows
            // this code prevents anything but numbers and decimal and more numbers
            if (!(char.IsDigit(e.KeyChar) || e.KeyChar == (char)Keys.Back || e.KeyChar == '.'))
            { e.Handled = true; }
            TextBox txtDecimal = sender as TextBox;
            if (e.KeyChar == '.' && txtDecimal.Text.Contains("."))
            {
                e.Handled = true;
            }
        }

        private void btnPause_Click(object sender, EventArgs e)
        {
            if (this.currentGraphingState == GraphingState.stopped || this.breakOut) return;
            if (this.runIt == true)
            {
                this.runIt = false;
                this.currentGraphingState = GraphingState.paused;
                this.btnPause.Text = "Continue";
                this.toolStripStatusLabel1.Text = "Paused";
            }
            else
            {
                this.runIt = true;
                this.currentGraphingState = GraphingState.graphing;
                this.btnPause.Text = "Pause";
                this.toolStripStatusLabel1.Text = "Graphing";
            }
        }

        private void btnClear_Click(object sender, EventArgs e)
        {
            this.graphSurface.Clear(this.panel4.BackColor);
            Interlocked.Increment(ref surfaceVersion);
            this.toolStripStatusLabel2.Text = "Clear";
            this.panel4.Invalidate();
            this.panel4.Update();
            this.toolStripStatusLabel2.Text = "Opaque";
        }

    }
}
