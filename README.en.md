# LocationSync

[فارسی](README.md) | **English**

![LocationSync v1.1](assets/banner.jpg)

Automatically synchronize your **OS Timezone** (Windows, Linux, and macOS) and **Browser Geolocation** (`navigator.geolocation`) with your current public IP address.

---

## Why LocationSync?

When using a VPN to access websites — especially **AI platforms**, cloud services, and geo-sensitive web apps — changing your IP address alone is often not enough. Many websites cross-check your IP against browser and OS metadata, such as:

- **System Timezone** (`Intl.DateTimeFormat().resolvedOptions().timeZone` and `Date().getTimezoneOffset()`)
- **Browser Geolocation API** (`navigator.geolocation`)

If your IP says Los Angeles while your system timezone or browser coordinates say another country, that mismatch is easy to detect. **LocationSync** monitors your public IP and keeps your system timezone and optional Chrome/Firefox geolocation coordinates aligned automatically.

> **Important:** After your VPN finishes connecting, **wait about 20–30 seconds** for LocationSync to confirm the new IP is stable before updating your system timezone (preventing unnecessary flips during brief VPN reconnects). If your browser was already open, refresh the tab or restart the browser.

> **Limitations:** LocationSync only manages `System Timezone` and `Browser Geolocation API`. Browser language (`Accept-Language`), `WebRTC` leaks, OS-native GPS/Location Services, and server-side IP checks are separate concerns.

> [!WARNING]
> **System Clock & Apps Warning:** Automatically changing your OS timezone **changes the local clock shown on your laptop/desktop** to match your VPN IP's country. This may affect or confuse apps that rely on local time — such as **calendars, alarms, reminders, scheduled tasks, meeting times, chat timestamps, and local logs** *(underlying UTC time remains unchanged).* If you don't want your system clock changed, set `"sync_timezone": false` in `config.json`.

---

## Zero-Prerequisite Download (Windows)

If you don't want to install Python, download the standalone **`LocationSync.exe`** from [**Releases**](https://github.com/tezerjani/LocationSync/releases):

- No Python or dependencies required
- Runs silently in the background (no flashing PowerShell/CMD window)
- Drop a shortcut into `Win + R` → `shell:startup` to start automatically at logon

---

## Running from Source

### Windows 11 / 10
```powershell
git clone https://github.com/tezerjani/LocationSync.git
cd LocationSync
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

Silent autostart via Windows Task Scheduler:
```powershell
.\setup_autostart.ps1
Start-ScheduledTask -TaskName "LocationSync"
```
Remove task: `.\setup_autostart.ps1 -Remove`

> Make sure Windows **Set time zone automatically** (`tzautoupdate`) is turned off.

### Linux (systemd / `timedatectl`)
```bash
git clone https://github.com/tezerjani/LocationSync.git
cd LocationSync
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
sudo .venv/bin/python main.py
```

### macOS (`systemsetup`)
```bash
git clone https://github.com/tezerjani/LocationSync.git
cd LocationSync
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
sudo .venv/bin/python main.py
```
> Turn off **Set time zone automatically using your current location** in macOS System Settings.

---

## Configuration (`config.json`)

```json
{
  "api_url": "https://ipwho.is/",
  "fallback_api_urls": [
    "https://ipinfo.io/json",
    "https://ipapi.co/json/"
  ],
  "check_interval": 10,
  "timezone_change_delay": 20,
  "server_host": "127.0.0.1",
  "server_port": 47891,
  "sync_timezone": true,
  "log_file": "logs/app.log"
}
```

Includes automatic API fallback (`ipwho.is` → `ipapi.co` → `ipinfo.io`) and SOCKS proxy support (`requests[socks]`) for proxy-based VPN clients.

---

## Browser Extension (Optional)

> **You do NOT need the extension for Timezone:** Chrome and Firefox read the timezone directly from your OS.
> The extension is only needed if you want to spoof **`navigator.geolocation`** when websites explicitly request your location.

- **Chrome (permanent):** `chrome://extensions` → enable **Developer mode** → **Load unpacked** → select `browser/chrome`.
- **Firefox (temporary):** `about:debugging#/runtime/this-firefox` → **Load Temporary Add-on...** → select `browser/firefox/manifest.json`.
- **Firefox Release (permanent):** Zip `browser/firefox` and submit it as **On your own (Unlisted)** on [addons.mozilla.org/developers](https://addons.mozilla.org/developers/) to get a signed `.xpi`.

---

## Security Notes

- Local API binds strictly to `127.0.0.1` with no wildcard CORS headers.
- Coordinates are strictly validated (`-90..90`, `-180..180`).
- Timezone identifiers are validated against a strict regex and allowlist before invoking `tzutil` (`CREATE_NO_WINDOW`), `timedatectl`, or `systemsetup` without `shell=True`.

---

## Credits

Original idea by **Yasin Saeedi mehr**:
- GitHub: [@yasin-saeedi](https://github.com/yasin-saeedi)
- Telegram: [@apypc](https://t.me/apypc)

---

## License

Released under the **MIT License** — see [LICENSE](LICENSE).
