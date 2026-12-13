using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Threading;
using System.Windows.Forms;

[assembly: System.Reflection.AssemblyVersion("0.2.0.0")]
[assembly: System.Reflection.AssemblyProduct("Papertrail")]
class Launcher : ApplicationContext {
    readonly Process service = new Process();
    readonly NotifyIcon tray = new NotifyIcon();
    readonly System.Windows.Forms.Timer timer = new System.Windows.Forms.Timer();
    readonly EventWaitHandle reopen;
    readonly string log;
    volatile string url;
    bool opened, stopping;
    int ticks;

    [STAThread]
    static void Main() {
        Application.EnableVisualStyles();
        bool first;
        using (var signal = new EventWaitHandle(false, EventResetMode.AutoReset,
                                                @"Local\Papertrail.Desktop.Open", out first)) {
            if (!first) { signal.Set(); return; }
            try { using (var app = new Launcher(signal)) Application.Run(app); }
            catch (Exception e) { MessageBox.Show(e.Message, "Papertrail could not start"); }
        }
    }
    Launcher(EventWaitHandle signal) {
        reopen = signal;
        string data = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Papertrail");
        Directory.CreateDirectory(data);
        log = Path.Combine(data, "startup.log");
        File.WriteAllText(log, "");
        string runtime = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "runtime");
        var info = new ProcessStartInfo(Path.Combine(runtime, "python.exe"), "-B -X utf8 -u desktop.py");
        info.WorkingDirectory = runtime;
        info.UseShellExecute = false;
        info.CreateNoWindow = true;
        info.RedirectStandardInput = info.RedirectStandardOutput = info.RedirectStandardError = true;
        service.StartInfo = info;
        service.OutputDataReceived += (s,e) => {
            ushort port;
            if (url == null && ushort.TryParse(e.Data, out port) && port > 0)
                url = "http://127.0.0.1:" + port + "/";
        };
        service.ErrorDataReceived += (s,e) => {
            if (e.Data != null) try { File.AppendAllText(log, e.Data + Environment.NewLine); } catch (IOException) {}
        };
        service.Start();
        service.BeginOutputReadLine();
        service.BeginErrorReadLine();
        tray.Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath);
        tray.Text = "Starting Papertrail…";
        tray.ContextMenu = new ContextMenu();
        tray.ContextMenu.MenuItems.Add("Open Papertrail", (s,e) => Open());
        tray.ContextMenu.MenuItems.Add("Quit Papertrail", (s,e) => Stop());
        tray.DoubleClick += (s,e) => Open();
        tray.Visible = true;
        timer.Interval = 250;
        timer.Tick += Tick;
        timer.Start();
    }
    void Open() {
        if (url == null || stopping) return;
        opened = true;
        tray.Text = "Papertrail • Right-click to quit";
        try { Process.Start(new ProcessStartInfo(url) { UseShellExecute = true }); }
        catch { MessageBox.Show("Open this address in your browser:\n" + url, "Papertrail"); }
    }
    void Stop() {
        if (stopping) return;
        stopping = true;
        tray.Text = "Papertrail • Finishing the current file";
        service.StandardInput.Close();
    }
    void Tick(object sender, EventArgs args) {
        if (service.HasExited) {
            timer.Stop();
            tray.Dispose();
            service.WaitForExit();
            if (!stopping)
                MessageBox.Show("Papertrail stopped unexpectedly. Please reinstall if this continues.\nDetails: " + log, "Papertrail");
            service.Dispose();
            ExitThread();
        } else if (!stopping) {
            if (url != null && (reopen.WaitOne(0) || !opened)) Open();
            if (url == null && ++ticks == 12)
                tray.ShowBalloonTip(4000, "Papertrail", "Preparing your library. Your browser will open shortly.", ToolTipIcon.Info);
        }
    }
}
