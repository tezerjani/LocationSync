# LocationSync

**فارسی** | [English](README.en.md)

![LocationSync v1.1](assets/banner.jpg)

هماهنگ‌سازی خودکار **منطقه زمانی (Timezone) سیستم‌عامل** (Windows، Linux و macOS) و **موقعیت مکانی مرورگر (`navigator.geolocation`)** با موقعیت IP عمومی فعلی.

---

## چرا LocationSync مفید است؟

وقتی با VPN یا IP یک کشور دیگر به وب‌سایت‌ها — به‌ویژه **سایت‌های هوش مصنوعی (AI)**، سرویس‌های ابری و پلتفرم‌های حساس به منطقه جغرافیایی — سر می‌زنید، فقط تغییر IP کافی نیست. بسیاری از وب‌سایت‌ها علاوه بر IP، متادیتای مرورگر و سیستم‌عامل را هم بررسی می‌کنند؛ مثل:

- **Timezone سیستم** (`Intl.DateTimeFormat().resolvedOptions().timeZone` و `Date().getTimezoneOffset()`)
- **مختصات Geolocation مرورگر** (`navigator.geolocation`)

اگر IP شما مثلاً روی لس‌آنجلس باشد ولی تایم‌زون سیستم یا مختصات مرورگر روی کشور دیگری باشد، این ناهماهنگی متادیتا به‌راحتی قابل تشخیص است. **LocationSync** به‌صورت خودکار IP عمومی را پایش می‌کند و با هر تغییر IP، تایم‌زون سیستم و مختصات شبیه‌سازی‌شده‌ی Chrome و Firefox را با آن همگام نگه می‌دارد تا متادیتای متناقض به این سایت‌ها ارسال نشود.

> **نکته‌ی مهم بعد از وصل کردن VPN:** بعد از اینکه VPN **کاملاً متصل شد**، حدود **۲۰ تا ۳۰ ثانیه صبر کنید** تا برنامه از پایداری IP جدید مطمئن شود و تایم‌زون سیستم را به‌روزرسانی کند (اگر VPN فقط لحظه‌ای قطع و وصل شود، تایم‌زون بی‌جهت تغییر نمی‌کند). اگر مرورگر از قبل باز بوده، یک‌بار تب را رفرش کنید یا مرورگر را بسته و باز کنید.

> **محدودیت‌ها:** این ابزار صرفاً `Timezone سیستم` و `Browser Geolocation API` را همگام می‌کند. مواردی مثل زبان مرورگر (`Accept-Language`)، نشت `WebRTC`، سرویس GPS داخلی سیستم‌عامل و تشخیص موقعیت سمت سرور از روی IP نیازمند تنظیمات جداگانه هستند.

> [!WARNING]
> **هشدار مهم درباره ساعت سیستم و برنامه‌ها:** با تغییر خودکار منطقه‌ی زمانی (Timezone)، **ساعت نمایش‌داده‌شده در لپ‌تاپ/سیستم شما هم مطابق کشور IP جدید تغییر می‌کند.** این موضوع می‌تواند روی برنامه‌هایی که به ساعت محلی وابسته‌اند — مثل **تقویم، یادآورها و آلارم‌ها، زمان جلسات، زمان‌بندی تسک‌ها، تاریخچه پیام‌رسان‌ها و لاگ برنامه‌ها** — تأثیر بگذارد یا نمایش ساعت آن‌ها را به‌هم بریزد *(هرچند زمان واقعی سیستم بر پایه‌ی UTC تغییر نمی‌کند).* اگر نمی‌خواهید ساعت ویندوز عوض شود، در `config.json` مقدار `"sync_timezone": false` را تنظیم کنید.

---

## استفاده بدون هیچ پیش‌نیازی (ویندوز)

اگر نمی‌خواهید Python نصب کنید، کافی است فایل آماده‌ی **`LocationSync.exe`** را از بخش [**Releases**](https://github.com/tezerjani/LocationSync/releases) دانلود و اجرا کنید:

- کاملاً بدون نیاز به نصب Python یا هیچ کتابخانه‌ای
- اجرای مخفی در پس‌زمینه (بدون باز و بسته شدن پنجره‌ی PowerShell/CMD)
- قابل قرار دادن در پوشه‌ی Startup ویندوز (`Win + R` ← `shell:startup`) برای اجرای خودکار با هر روشن‌شدن ویندوز

---

## سه مفهوم کلیدی در معماری پروژه

در این پروژه سه مفهوم به‌طور عمد از هم جدا نگه داشته شده‌اند:

1. **IP Location:** موقعیت تخمینی که از روی IP عمومی (توسط سرویس `ipwho.is`) دریافت می‌شود.
2. **System Timezone / Location:** منطقه زمانی سیستم‌عامل که برنامه‌ها و مرورگرها آن را می‌خوانند (تغییر Timezone جایگزین تغییر GPS داخلی سیستم نیست).
3. **Browser Geolocation:** مختصاتی که وب‌سایت از API موقعیت مرورگر (`navigator.geolocation`) درخواست می‌کند.

---

## ویژگی‌ها

- تشخیص خودکار تغییر IP عمومی (پیش‌فرض هر ۲۰ ثانیه) از طریق [ipwho.is](https://ipwho.is/) بدون نیاز به API Key
- پشتیبانی کراس‌پلتفرم از **Windows 10/11** (`tzutil` با `CREATE_NO_WINDOW`)، **Linux** (`timedatectl`) و **macOS** (`systemsetup`)
- تبدیل دقیق شناسه `IANA` (مثل `America/Los_Angeles`) به شناسه رسمی ویندوز (مثل `Pacific Standard Time`) با جدول آفلاین **Unicode CLDR** (`445` شناسه IANA در `142` منطقه زمانی ویندوز، با پشتیبانی صحیح از DST)
- سرور محلی محدود به `127.0.0.1` (بدون CORS باز) برای ارسال امن مختصات به افزونه‌های مرورگر
- افزونه‌ی اختصاصی **Manifest V3** برای **Chrome** و **Firefox (128+)** با کلید فعال/غیرفعال کردن
- لاگ‌گیری چرخشی در `logs/app.log` (حداکثر ۱ مگابایت، ۲ فایل پشتیبان)
- اجرای خودکار و مخفی در ویندوز با `setup_autostart.ps1` (Windows Task Scheduler)

---

## ساختار پوشه‌ها

```text
LocationSync/
├── main.py                      # هسته‌ی اصلی برنامه و هماهنگ‌ساز
├── config.json                  # تنظیمات (API، بازه‌ی بررسی، پورت محلی، مسیر لاگ)
├── requirements.txt             # وابستگی‌های Python (فقط requests)
├── setup_autostart.ps1          # ثبت/حذف اجرای خودکار در Windows Task Scheduler
├── .github/workflows/ci.yml     # تست خودکار روی Windows، Linux و macOS
│
├── core/
│   ├── location_server.py       # سرور محلی 127.0.0.1 برای ارتباط با مرورگرها
│   └── system_timezone.py       # مبدل و انتخاب‌گر کراس‌پلتفرم (Windows / Linux / macOS)
│
├── windows/
│   ├── timezone_manager.py      # تغییر مخفی Timezone ویندوز با tzutil
│   └── windows_zones.json       # نگاشت کامل IANA به Windows Time Zone (CLDR)
│
├── browser/
│   ├── chrome/                  # افزونه‌ی اختصاصی Chrome (MV3)
│   └── firefox/                 # افزونه‌ی اختصاصی Firefox 128+ (MV3)
│
└── logs/
    └── app.log                  # فایل لاگ (به‌صورت خودکار ساخته می‌شود)
```

---

## اجرا از سورس‌کد

### Windows 11 / 10
```powershell
git clone https://github.com/tezerjani/LocationSync.git
cd LocationSync
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

ثبت اجرای خودکار و مخفی در پس‌زمینه:
```powershell
.\setup_autostart.ps1
Start-ScheduledTask -TaskName "LocationSync"
```
حذف تسک: `.\setup_autostart.ps1 -Remove`

> در تنظیمات ویندوز مطمئن شوید گزینه‌ی **Set time zone automatically** (`tzautoupdate`) خاموش است.

### Linux (Ubuntu / Debian / Fedora / ...)
```bash
git clone https://github.com/tezerjani/LocationSync.git
cd LocationSync
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
sudo .venv/bin/python main.py
```
> دستور `timedatectl set-timezone` معمولاً به دسترسی `sudo` یا مجوز polkit نیاز دارد. در محیط‌های systemd می‌توانید آن را به‌صورت `systemd service` هم اجرا کنید.

### macOS
```bash
git clone https://github.com/tezerjani/LocationSync.git
cd LocationSync
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
sudo .venv/bin/python main.py
```
> دستور `systemsetup -settimezone` در macOS نیازمند دسترسی مدیر (`sudo`) است. مطمئن شوید گزینه‌ی **Set time zone automatically using your current location** در System Settings خاموش است.

---

## تنظیمات (`config.json`)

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

- `fallback_api_urls`: سرویس‌های جایگزین (در صورت خطای SSL، Timeout یا محدودیت `ipwho.is` به‌ترتیب بررسی می‌شوند).
- `check_interval`: فاصله زمانی بررسی IP به ثانیه (پیش‌فرض `10`، حداقل `5`).
- `timezone_change_delay`: مدت‌زمان صبر (به ثانیه، پیش‌فرض `20`) پس از تغییر IP قبل از عوض کردن Timezone، تا در صورت قطع و وصل کوتاه‌مدت VPN تغییر ناخواسته رخ ندهد.
- `server_port`: پورت سرور محلی برای ارتباط افزونه‌های Chrome و Firefox.
- `sync_timezone`: اگر `false` باشد فقط سرور محلی مختصات آپدیت می‌شود و Timezone سیستم تغییر نمی‌کند.

---

## نصب افزونه‌ی مرورگر (اختیاری ولی پیشنهادی)

> **حتماً نیازی به نصب افزونه نیست:** برای **Timezone** مرورگرها مقدار آن را مستقیم از سیستم‌عامل می‌خوانند (فقط در صورت باز بودن تب قبلی، رفرش یا بازگشایی مرورگر لازم است).
> افزونه فقط برای همگام‌سازی **`navigator.geolocation`** (وقتی وب‌سایت اجازه‌ی دسترسی به موقعیت مکانی می‌خواهد) استفاده می‌شود.

### Chrome (دائمی)
1. به آدرس `chrome://extensions` بروید.
2. گزینه‌ی `Developer mode` را روشن کنید.
3. روی `Load unpacked` بزنید و پوشه‌ی `browser/chrome` را انتخاب کنید.

### Firefox
- **موقت (برای تست):** `about:debugging#/runtime/this-firefox` ← `Load Temporary Add-on...` ← انتخاب `browser/firefox/manifest.json`
- **دائمی در Firefox Release:** محتوای پوشه‌ی `browser/firefox` را فشرده (`.zip`) کرده و در [addons.mozilla.org/developers](https://addons.mozilla.org/developers/) به‌صورت **On your own (Unlisted)** آپلود کنید تا فایل `.xpi` امضاشده و دائمی دریافت کنید. *(در Firefox Developer Edition / Nightly بدون امضا نیز قابل نصب دائمی است.)*

---

## امنیت و حریم خصوصی

- سرور محلی فقط روی `127.0.0.1` اجرا می‌شود و از شبکه‌ی بیرونی قابل دسترسی نیست.
- هدر CORS باز (`*`) ارسال نمی‌شود تا وب‌سایت‌ها نتوانند مستقیم به سرویس محلی دسترسی داشته باشند.
- اعتبارسنجی مختصات جغرافیایی (`-90..90` و `-180..180`)، اعتبارسنجی نام IANA با Regex و لیست سفید قبل از فراخوانی `tzutil` / `timedatectl` / `systemsetup` (بدون `shell=True`) انجام می‌شود.

---

## قدردانی (Credits)

ایده‌ی اولیه‌ی این پروژه از **یاسین سعیدی مهر** بوده است:
- GitHub: [@yasin-saeedi](https://github.com/yasin-saeedi)
- Telegram: [@apypc](https://t.me/apypc)

---

## مجوز (License)

این پروژه تحت مجوز **MIT** منتشر شده است. جزئیات بیشتر در فایل [LICENSE](LICENSE).
