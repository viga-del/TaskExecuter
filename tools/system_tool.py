import subprocess
import webbrowser
import urllib.parse
import os
import sys
import platform
import shutil
import pyperclip
from datetime import datetime


def run_system_action(action: str, params: dict) -> str:
    """
    Execute a system-level action on the laptop.
    action: one of the supported action types
    params: dict of parameters for the action
    """
    action = action.lower().strip()

    # ── MEDIA ─────────────────────────────────────────────────────────────────
    if action == "play_on_spotify":
        query = params.get("query", "")
        search_query = urllib.parse.quote(query)
        try:
            import time
            import pyautogui
            os.startfile(f"spotify:search:{search_query}")
            time.sleep(3)  # wait for Spotify to open and load results
            # Press Tab to focus first result, then Enter to play
            pyautogui.hotkey('alt', 'tab')  # bring Spotify to front
            time.sleep(0.5)
            pyautogui.press('tab')          # focus first result
            time.sleep(0.2)
            pyautogui.press('enter')        # play it
            return f"Playing on Spotify: {query}"
        except Exception as e:
            webbrowser.open(f"https://open.spotify.com/search/{search_query}")
            return f"Opened Spotify web search for: {query}"

    if action in ("play_song", "play_video"):
        query = params.get("query", "")
        video_id = _yt_first_video_id(query)
        if video_id:
            # Use YouTube embed with autoplay — bypasses browser autoplay block
            url = f"https://www.youtube.com/embed/{video_id}?autoplay=1"
            webbrowser.open(url)
            return f"Playing on YouTube: {query}"
        search_query = urllib.parse.quote(query)
        webbrowser.open(f"https://www.youtube.com/results?search_query={search_query}")
        return f"Opened YouTube search for: {query}"

    if action == "pause_media":
        # Send media key via PowerShell
        _ps("(New-Object -ComObject WScript.Shell).SendKeys([char]179)")
        return "Sent pause/play media key"

    if action == "next_track":
        _ps("(New-Object -ComObject WScript.Shell).SendKeys([char]176)")
        return "Sent next track key"

    if action == "prev_track":
        _ps("(New-Object -ComObject WScript.Shell).SendKeys([char]177)")
        return "Sent previous track key"

    # ── VOLUME ────────────────────────────────────────────────────────────────
    if action == "volume_up":
        steps = int(params.get("steps", 5))
        for _ in range(steps):
            _ps("(New-Object -ComObject WScript.Shell).SendKeys([char]175)")
        return f"Volume increased by {steps} steps"

    if action == "volume_down":
        steps = int(params.get("steps", 5))
        for _ in range(steps):
            _ps("(New-Object -ComObject WScript.Shell).SendKeys([char]174)")
        return f"Volume decreased by {steps} steps"

    if action == "mute":
        _ps("(New-Object -ComObject WScript.Shell).SendKeys([char]173)")
        return "Toggled mute"

    if action == "set_volume":
        level = int(params.get("level", 50))
        _ps(f"""
$obj = New-Object -ComObject WScript.Shell
Add-Type -TypeDefinition @'
using System.Runtime.InteropServices;
[Guid("5CDF2C82-841E-4546-9722-0CF74078229A"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IAudioEndpointVolume {{ int f(); int ff(); int fff(); int SetMasterVolumeLevelScalar(float fLevel, System.Guid pguidEventContext); }}
[Guid("BCDE0395-E52F-467C-8E3D-C4579291692E"), ClassInterface(ClassInterfaceType.None)]
class MMDeviceEnumerator {{}}
'@
""")
        # Simpler approach: use nircmd if available, else PowerShell audio
        nircmd = shutil.which("nircmd")
        if nircmd:
            subprocess.run([nircmd, "setsysvolume", str(int(level * 655.35))], check=False)
        else:
            # Use PowerShell with audio API
            _ps(f"$wshShell = New-Object -ComObject WScript.Shell; [audio]::Volume = {level/100}")
        return f"Volume set to {level}%"

    # ── OPEN APPS ─────────────────────────────────────────────────────────────
    if action == "open_app":
        app = params.get("app", "").lower().strip()

        # Windows Store / URI apps
        uri_map = {
            "whatsapp": "whatsapp:",
            "settings": "ms-settings:",
            "camera": "microsoft.windows.camera:",
            "paint 3d": "ms-paint:",
            "photos": "ms-photos:",
            "maps": "bingmaps:",
            "mail": "outlookmail:",
            "calendar": "outlookcal:",
            "clock": "ms-clock:",
            "weather": "bingweather:",
            "store": "ms-windows-store:",
            "xbox": "xbox:",
            "teams": "msteams:",
            "onenote": "onenote:",
            "skype": "skype:",
            "telegram": "tg:",
        }

        # Regular .exe apps
        exe_map = {
            "notepad": "notepad.exe",
            "calculator": "calc.exe",
            "paint": "mspaint.exe",
            "file explorer": "explorer.exe",
            "explorer": "explorer.exe",
            "task manager": "taskmgr.exe",
            "cmd": "cmd.exe",
            "command prompt": "cmd.exe",
            "powershell": "powershell.exe",
            "word": "winword.exe",
            "excel": "excel.exe",
            "powerpoint": "powerpnt.exe",
            "chrome": "chrome.exe",
            "google chrome": "chrome.exe",
            "firefox": "firefox.exe",
            "edge": "msedge.exe",
            "microsoft edge": "msedge.exe",
            "vlc": "vlc.exe",
            "spotify": "spotify.exe",
            "vs code": "code.exe",
            "vscode": "code.exe",
            "visual studio code": "code.exe",
            "snipping tool": "snippingtool.exe",
            "control panel": "control.exe",
            "zoom": "zoom.exe",
            "discord": "discord.exe",
            "slack": "slack.exe",
            "obs": "obs64.exe",
            "steam": "steam.exe",
            "winrar": "winrar.exe",
            "7zip": "7zfm.exe",
            "7-zip": "7zfm.exe",
            "notepad++": "notepad++.exe",
        }

        # Check URI map first
        if app in uri_map:
            os.startfile(uri_map[app])
            return f"Opened {app}"

        # Check exe map
        if app in exe_map:
            subprocess.Popen(exe_map[app], shell=True)
            return f"Opened {app}"

        # Fallback: search common install paths
        search_paths = [
            os.path.expandvars(r"%LOCALAPPDATA%\Programs"),
            os.path.expandvars(r"%APPDATA%"),
            r"C:\Program Files",
            r"C:\Program Files (x86)",
            os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WindowsApps"),
        ]
        app_exe = app.replace(" ", "") + ".exe"
        for base in search_paths:
            for root, dirs, files in os.walk(base):
                for f in files:
                    if f.lower() == app_exe or f.lower() == app + ".exe":
                        subprocess.Popen(os.path.join(root, f), shell=True)
                        return f"Opened {app} from {root}"
                # Limit depth to avoid long scans
                dirs[:] = [d for d in dirs if not d.startswith(".")][:5]

        # Last resort: try running it directly by name
        subprocess.Popen(app, shell=True)
        return f"Attempted to open {app}"

    # ── OPEN WEBSITE ──────────────────────────────────────────────────────────
    if action == "open_website":
        url = params.get("url", "")
        if not url.startswith("http"):
            url = "https://" + url
        webbrowser.open(url)
        return f"Opened website: {url}"

    # ── OPEN FILE / FOLDER ────────────────────────────────────────────────────
    if action == "open_file":
        path = params.get("path", "")
        os.startfile(path)
        return f"Opened file: {path}"

    if action == "open_folder":
        path = params.get("path", os.path.expanduser("~"))
        subprocess.Popen(f'explorer "{path}"')
        return f"Opened folder: {path}"

    # ── SCREENSHOT ────────────────────────────────────────────────────────────
    if action == "screenshot":
        try:
            import PIL.ImageGrab as ImageGrab
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            path = os.path.join(os.path.expanduser("~"), "Desktop", f"screenshot_{ts}.png")
            img = ImageGrab.grab()
            img.save(path)
            return f"Screenshot saved to: {path}"
        except ImportError:
            # Fallback: use PowerShell
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            path = os.path.join(os.path.expanduser("~"), "Desktop", f"screenshot_{ts}.png")
            _ps(f'Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Screen]::PrimaryScreen | Out-Null; $bmp = New-Object System.Drawing.Bitmap([System.Windows.Forms.Screen]::PrimaryScreen.Bounds.Width, [System.Windows.Forms.Screen]::PrimaryScreen.Bounds.Height); $g = [System.Drawing.Graphics]::FromImage($bmp); $g.CopyFromScreen(0,0,0,0,$bmp.Size); $bmp.Save("{path}")')
            return f"Screenshot saved to: {path}"

    # ── SYSTEM INFO ───────────────────────────────────────────────────────────
    if action == "system_info":
        info = {
            "os": platform.system() + " " + platform.release(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "python": sys.version.split()[0],
        }
        try:
            import psutil
            info["cpu_percent"] = f"{psutil.cpu_percent(interval=1)}%"
            info["ram_total"] = f"{psutil.virtual_memory().total // (1024**3)} GB"
            info["ram_used"] = f"{psutil.virtual_memory().percent}%"
            disk = psutil.disk_usage("/")
            info["disk_total"] = f"{disk.total // (1024**3)} GB"
            info["disk_free"] = f"{disk.free // (1024**3)} GB"
            battery = psutil.sensors_battery()
            if battery:
                info["battery"] = f"{battery.percent}% {'(charging)' if battery.power_plugged else '(not charging)'}"
        except ImportError:
            pass
        return str(info)

    if action == "battery_status":
        try:
            import psutil
            b = psutil.sensors_battery()
            if b:
                return f"Battery: {b.percent}% {'(charging)' if b.power_plugged else '(discharging)'}"
            return "Battery info not available"
        except ImportError:
            result = _ps("(Get-WmiObject Win32_Battery).EstimatedChargeRemaining")
            return f"Battery: {result.strip()}%"

    # ── CLIPBOARD ─────────────────────────────────────────────────────────────
    if action == "copy_to_clipboard":
        text = params.get("text", "")
        pyperclip.copy(text)
        return f"Copied to clipboard: {text[:50]}"

    if action == "get_clipboard":
        text = pyperclip.paste()
        return f"Clipboard content: {text[:200]}"

    # ── CREATE FILE ───────────────────────────────────────────────────────────
    if action == "create_file":
        path = params.get("path", "")
        content = params.get("content", "")
        path = os.path.expanduser(path)
        os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"File created: {path}"

    if action == "read_file":
        path = os.path.expanduser(params.get("path", ""))
        with open(path, "r", encoding="utf-8") as f:
            content = f.read(2000)
        return f"File content:\n{content}"

    if action == "delete_file":
        path = os.path.expanduser(params.get("path", ""))
        os.remove(path)
        return f"Deleted file: {path}"

    # ── NOTIFICATIONS ─────────────────────────────────────────────────────────
    if action == "notify":
        title = params.get("title", "Task Executor")
        message = params.get("message", "")
        try:
            from plyer import notification
            notification.notify(title=title, message=message, timeout=5)
        except ImportError:
            _ps(f'[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null; $template = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02); $template.SelectSingleNode("//text[@id=\'1\']").InnerText = "{title}"; $template.SelectSingleNode("//text[@id=\'2\']").InnerText = "{message}"; $toast = [Windows.UI.Notifications.ToastNotification]::new($template); [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier("TaskExecutor").Show($toast)')
        return f"Notification sent: {title} — {message}"

    # ── SHUTDOWN / RESTART / SLEEP ────────────────────────────────────────────
    if action == "shutdown":
        delay = params.get("delay", 0)
        subprocess.run(f"shutdown /s /t {delay}", shell=True)
        return f"Shutdown scheduled in {delay} seconds"

    if action == "restart":
        delay = params.get("delay", 0)
        subprocess.run(f"shutdown /r /t {delay}", shell=True)
        return f"Restart scheduled in {delay} seconds"

    if action == "sleep":
        subprocess.run("rundll32.exe powrprof.dll,SetSuspendState 0,1,0", shell=True)
        return "System going to sleep"

    if action == "lock":
        subprocess.run("rundll32.exe user32.dll,LockWorkStation", shell=True)
        return "Screen locked"

    if action == "cancel_shutdown":
        subprocess.run("shutdown /a", shell=True)
        return "Shutdown/restart cancelled"

    # ── BRIGHTNESS ────────────────────────────────────────────────────────────
    if action == "set_brightness":
        level = int(params.get("level", 50))
        _ps(f"(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1,{level})")
        return f"Brightness set to {level}%"

    # ── WIFI / NETWORK ────────────────────────────────────────────────────────
    if action == "wifi_status":
        result = _ps("netsh wlan show interfaces | Select-String 'SSID|State|Signal'")
        return result.strip() or "WiFi info retrieved"

    if action == "ip_address":
        result = _ps("(Get-NetIPAddress -AddressFamily IPv4 | Where-Object {$_.InterfaceAlias -notlike '*Loopback*'}).IPAddress")
        return f"IP Address: {result.strip()}"

    # ── RUNNING PROCESSES ─────────────────────────────────────────────────────
    if action == "list_processes":
        result = _ps("Get-Process | Sort-Object CPU -Descending | Select-Object -First 10 Name, CPU, WorkingSet | Format-Table -AutoSize | Out-String")
        return result.strip()

    if action == "kill_process":
        name = params.get("name", "")
        subprocess.run(f"taskkill /F /IM {name}", shell=True)
        return f"Killed process: {name}"

    # ── DATE / TIME ───────────────────────────────────────────────────────────
    if action == "get_time":
        return f"Current time: {datetime.now().strftime('%I:%M %p, %A %d %B %Y')}"

    # ── TYPE TEXT ─────────────────────────────────────────────────────────────
    if action == "type_text":
        text = params.get("text", "")
        _ps(f"(New-Object -ComObject WScript.Shell).SendKeys('{text}')")
        return f"Typed: {text}"

    # ── RUN COMMAND ───────────────────────────────────────────────────────────
    if action == "run_command":
        cmd = params.get("command", "")
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=15)
        return result.stdout or result.stderr or "Command executed"

    return f"Unknown action: {action}"


def _yt_first_video_id(query: str) -> str:
    """Return the first YouTube video ID for a search query."""
    try:
        from youtubesearchpython import VideosSearch
        results = VideosSearch(query, limit=1).result()["result"]
        if results:
            return results[0]["id"]
    except Exception:
        pass
    # fallback: scrape YouTube search page
    try:
        import re
        import urllib.request
        url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=8).read().decode()
        ids = re.findall(r'"videoId":"([a-zA-Z0-9_-]{11})"', html)
        return ids[0] if ids else ""
    except Exception:
        return ""


def _ps(script: str) -> str:
    """Run a PowerShell command and return output."""
    result = subprocess.run(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
        capture_output=True, text=True, timeout=15
    )
    return result.stdout or result.stderr
