using System;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Diagnostics;
using System.Windows.Forms;
using Microsoft.Win32;

class Installer
{
    const string APPNAME = "终末地技能轴";
    static string LOG = Path.Combine(Path.GetTempPath(), "endfield_install.log");

    static void Log(string m)
    {
        try { File.AppendAllText(LOG, DateTime.Now.ToString("HH:mm:ss") + "  " + m + "\r\n"); }
        catch { }
    }

    static int Main(string[] args)
    {
        try
        {
            Log("start");
            string dest = Environment.GetEnvironmentVariable("ENFIELD_TESTDIR");
            Log("TESTDIR=" + (dest ?? "<null>"));
            bool testing = !string.IsNullOrEmpty(dest);
            if (string.IsNullOrEmpty(dest))
                dest = Path.Combine(
                    Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                    "EndfieldAxisHUD");

            Directory.CreateDirectory(dest);
            Log("dest=" + dest);

            string axis = Path.Combine(dest, "axis.txt");
            string bak = axis + ".bak";
            if (File.Exists(axis))
                try { File.Copy(axis, bak, true); } catch { }

            ExtractAll(dest);
            Log("extracted");

            if (File.Exists(bak))
                try { File.Copy(bak, axis, true); File.Delete(bak); } catch { }

            if (!testing)
            {
                MakeShortcuts(dest);
                Log("shortcuts done");
                if (RegisterUninstall(dest)) Log("arp done");
            }

            if (!testing)
            {
                bool ok = TryLaunch(dest);
                Log("launch=" + ok);
                MessageBox.Show(
                    (ok ? "装好了！\n\n" : "装好了（应用没能自动启动，点桌面图标就行）。\n\n") +
                    "安装位置：\n" + dest +
                    "\n\n启动：桌面 / 开始菜单的「" + APPNAME + "」\n" +
                    "卸载：开始菜单「卸载 " + APPNAME + "」，或直接在程序目录双击 卸载.bat\n" +
                    "改轴：编辑同目录 axis.txt，存盘自动重载（游戏里按 F11 打开）",
                    APPNAME + " · 安装完成",
                    MessageBoxButtons.OK, MessageBoxIcon.Information);
            }
            Log("done");
            return 0;
        }
        catch (Exception ex)
        {
            Log("ERROR " + ex);
            MessageBox.Show("安装失败：" + ex.Message, APPNAME,
                            MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        }
    }

    static void ExtractAll(string dest)
    {
        var asm = Assembly.GetExecutingAssembly();
        Stream s = asm.GetManifestResourceStream("payload.zip");
        if (s == null) throw new Exception("安装包里缺少 payload");
        string root = Path.GetFullPath(dest);
        using (var za = new ZipArchive(s, ZipArchiveMode.Read))
        {
            foreach (var e in za.Entries)
            {
                string name = e.FullName.Replace('/', Path.DirectorySeparatorChar);
                string target = Path.GetFullPath(Path.Combine(root, name));
                if (!target.StartsWith(root, StringComparison.OrdinalIgnoreCase))
                    continue;
                if (string.IsNullOrEmpty(e.Name))
                {
                    Directory.CreateDirectory(target);
                    continue;
                }
                string dir = Path.GetDirectoryName(target);
                if (!string.IsNullOrEmpty(dir)) Directory.CreateDirectory(dir);
                e.ExtractToFile(target, true);
            }
        }
    }

    static void MakeLnk(Type shellType, object shell, string lnk, string target,
                        string wd, string desc)
    {
        try
        {
            object sc = shellType.InvokeMember("CreateShortcut",
                BindingFlags.InvokeMethod, null, shell, new object[] { lnk });
            Type st = sc.GetType();
            st.InvokeMember("TargetPath", BindingFlags.SetProperty, null, sc, new object[] { target });
            st.InvokeMember("WorkingDirectory", BindingFlags.SetProperty, null, sc, new object[] { wd });
            st.InvokeMember("Description", BindingFlags.SetProperty, null, sc, new object[] { desc });
            st.InvokeMember("WindowStyle", BindingFlags.SetProperty, null, sc, new object[] { 1 });
            st.InvokeMember("Save", BindingFlags.InvokeMethod, null, sc, null);
        }
        catch (Exception e) { Log("lnk failed: " + e.Message); }
    }

    static void MakeShortcuts(string dest)
    {
        Type shellType = Type.GetTypeFromProgID("WScript.Shell");
        if (shellType == null) return;
        object shell = Activator.CreateInstance(shellType);

        string runner = Path.Combine(dest, "run.bat");
        string uninst = Path.Combine(dest, "卸载.bat");
        string desk = Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory);
        string menu = Environment.GetFolderPath(Environment.SpecialFolder.Programs);

        if (Directory.Exists(desk))
            MakeLnk(shellType, shell, Path.Combine(desk, APPNAME + ".lnk"), runner, dest, APPNAME);
        string studio = Path.Combine(dest, "打开排轴器.bat");
        if (Directory.Exists(menu))
        {
            MakeLnk(shellType, shell, Path.Combine(menu, APPNAME + ".lnk"), runner, dest, APPNAME);
            if (File.Exists(studio))
                MakeLnk(shellType, shell, Path.Combine(menu, "终末地排轴器.lnk"),
                        studio, dest, "终末地 排轴器（网页版）");
            if (File.Exists(uninst))
                MakeLnk(shellType, shell, Path.Combine(menu, "卸载 " + APPNAME + ".lnk"),
                        uninst, dest, "卸载 " + APPNAME);
        }
    }

    static bool RegisterUninstall(string dest)
    {
        try
        {
            string uni = Path.Combine(dest, "卸载.bat");
            using (RegistryKey k = Registry.CurrentUser.CreateSubKey(
                @"Software\Microsoft\Windows\CurrentVersion\Uninstall\EndfieldAxisHUD"))
            {
                if (k == null) return false;
                k.SetValue("DisplayName", APPNAME);
                k.SetValue("DisplayVersion", "1.0");
                k.SetValue("Publisher", "personal build");
                k.SetValue("InstallLocation", dest);
                k.SetValue("UninstallString", "\"" + uni + "\"");
                k.SetValue("NoModify", 1, RegistryValueKind.DWord);
                k.SetValue("NoRepair", 1, RegistryValueKind.DWord);
            }
            return true;
        }
        catch (Exception e) { Log("arp failed: " + e.Message); return false; }
    }

    static bool TryLaunch(string dest)
    {
        try
        {
            string py = Path.Combine(dest, @"python\pythonw.exe");
            string app = Path.Combine(dest, "endfield_hud.py");
            if (!File.Exists(py) || !File.Exists(app)) return false;
            var psi = new ProcessStartInfo(py, "\"" + app + "\"");
            psi.WorkingDirectory = dest;
            psi.UseShellExecute = false;
            Process.Start(psi);
            return true;
        }
        catch { return false; }
    }
}
