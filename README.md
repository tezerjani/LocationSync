# LocationSync

هماهنگ‌سازی خودکار **منطقه زمانی (Timezone) ویندوز 11** و **موقعیت مکانی مرورگر (`navigator.geolocation`)** با موقعیت IP عمومی فعلی.

---

## چرا LocationSync مفید است؟

وقتی با VPN یا IP یک کشور دیگر به وب‌سایت‌ها — به‌ویژه **سایت‌های هوش مصنوعی (AI)**، سرویس‌های ابری و پلتفرم‌های حساس به منطقه جغرافیایی — سر می‌زنید، فقط تغییر IP کافی نیست. بسیاری از وب‌سایت‌ها علاوه بر IP، متادیتای مرورگر و سیستم‌عامل را هم بررسی می‌کنند؛ مثل:

- **Timezone سیستم** (`Intl.DateTimeFormat().resolvedOptions().timeZone` و `Date().getTimezoneOffset()`)
- **مختصات Geolocation مرورگر** (`navigator.geolocation`)

اگر IP شما مثلا روی لس‌آنجلس باشد ولی تایم‌زون ویندوز یا مختصات مرورگر روی کشور دیگری باشد، این ناهماهنگی متادیتا به‌راحتی قابل تشخیص است. **LocationSync** به‌صورت خودکار IP عمومی را پایش می‌کند و با هر تغییر IP، تایم‌زون ویندوز و مختصات شبیه‌سازی‌شده‌ی Chrome و Firefox را با آن همگام نگه می‌دارد تا متادیتای متناقض به این سایت‌ها ارسال نشود.

> **توجه درباره محدودیت‌ها:** این ابزار صرفاً `Timezone ویندوز` و `Browser Geolocation API` را همگام می‌کند. مواردی مثل زبان مرورگر (`Accept-Language`)، نشت `WebRTC`، سرویس موقعیت مکانی خود ویندوز (`Windows Location Services`) و تشخیص موقعیت سمت سرور از روی IP نیازمند تنظیمات جداگانه هستند.

---

## سه مفهوم کلیدی در معماری پروژه

در این پروژه سه مفهوم به‌طور عمد از هم جدا نگه داشته شده‌اند:

1. **IP Location:** موقعیت تخمینی که از روی IP عمومی (توسط سرویس `ipwho.is`) دریافت می‌شود.
2. **System Timezone / Location:** منطقه زمانی ویندوز که برنامه‌ها و مرورگرها آن را از سیستم‌عامل می‌خوانند (تغییر Timezone جایگزین تغییر GPS/Location Services خود ویندوز نیست).
3. **Browser Geolocation:** مختصاتی که وب‌سایت از API موقعیت مرورگر (`navigator.geolocation`) درخواست می‌کند.

---

## ویژگی‌ها

- تشخیص خودکار تغییر IP عمومی (پیش‌فرض هر ۲۰ ثانیه) از طریق [ipwho.is](https://ipwho.is/) بدون نیاز به API Key
- تبدیل دقیق شناسه منطقه زمانی `IANA` (مثل `America/Los_Angeles`) به شناسه رسمی ویندوز (مثل `Pacific Standard Time`) با استفاده از جدول آفلاین **Unicode CLDR** (`445` شناسه IANA در `142` منطقه زمانی ویندوز، با پشتیبانی صحیح از DST)
- تغییر امن Timezone ویندوز با دستور رسمی `tzutil` (فقط Timezone تغییر می‌کند و ساعت واقعی سیستم با UTC هماهنگ می‌ماند)
- سرور محلی محدود به `127.0.0.1` (بدون CORS باز) برای ارسال امن مختصات به افزونه‌های مرورگر
- افزونه‌ی اختصاصی **Manifest V3** برای **Chrome** و **Firefox (128+)** با کلید فعال/غیرفعال کردن شبیه‌سازی
- لاگ‌گیری چرخشی در `logs/app.log` (حداکثر ۱ مگابایت، ۲ فایل پشتیبان)
- اسکریپت آماده‌ی اجرای خودکار و مخفی در پس‌زمینه از طریق **Windows Task Scheduler**

---

## ساختار پوشه‌ها

```text
LocationSync/
├── main.py                      # هسته‌ی اصلی برنامه و هماهنگ‌ساز
├── config.json                  # تنظیمات (API، بازه‌ی بررسی، پورت محلی، مسیر لاگ)
├── requirements.txt             # وابستگی‌های Python (فقط requests)
├── setup_autostart.ps1          # ثبت/حذف اجرای خودکار در Task Scheduler
│
├── core/
│   └── location_server.py       # سرور محلی 127.0.0.1 برای ارتباط با مرورگرها
│
├── windows/
│   ├── timezone_manager.py      # مبدل و مدیر تغییر Timezone ویندوز با tzutil
│   └── windows_zones.json       # نگاشت کامل IANA به Windows Time Zone (CLDR)
│
├── browser/
│   ├── chrome/                  # افزونه‌ی اختصاصی Chrome (MV3)
│   │   ├── manifest.json
│   │   ├── background.js
│   │   ├── bridge.js
│   │   ├── geolocation.js
│   │   ├── popup.html
│   │   └── popup.js
│   └── firefox/                 # افزونه‌ی اختصاصی Firefox 128+ (MV3)
│       ├── manifest.json
│       ├── background.js
│       ├── bridge.js
│       ├── geolocation.js
│       ├── popup.html
│       └── popup.js
│
└── logs/
    └── app.log                  # فایل لاگ (به‌صورت خودکار ساخته می‌شود)
```

---

## پیش‌نیازها

- **Windows 11** (یا Windows 10)
- **Python 3.12+**
- مرورگر **Chrome** و/یا **Firefox 128+**

---

## نصب و راه‌اندازی

در PowerShell:

```powershell
git clone https://github.com/tezerjani/LocationSync.git
cd LocationSync
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

اجرای دستی برای تست:

```powershell
python main.py
```

با تغییر IP (قطع و وصل VPN)، خروجی و تغییر Timezone ویندوز در ترمینال و در `logs/app.log` نمایش داده می‌شود.

---

## تنظیمات (`config.json`)

```json
{
  "api_url": "https://ipwho.is/",
  "check_interval": 20,
  "server_host": "127.0.0.1",
  "server_port": 47891,
  "sync_timezone": true,
  "log_file": "logs/app.log"
}
```

- `check_interval`: فاصله زمانی بررسی IP به ثانیه (حداقل `5`).
- `server_port`: پورت سرور محلی برای ارتباط افزونه‌های Chrome و Firefox.
- `sync_timezone`: اگر `false` باشد فقط سرور محلی مختصات آپدیت می‌شود و Timezone ویندوز تغییر نمی‌کند.

---

## اجرای خودکار و دائمی هنگام روشن شدن ویندوز

```powershell
.\setup_autostart.ps1
Start-ScheduledTask -TaskName "LocationSync"
```

این اسکریپت یک تسک در **Windows Task Scheduler** می‌سازد تا `main.py` به‌صورت مخفی (`pythonw.exe`) با هر ورود به ویندوز اجرا شود.

برای حذف تسک:

```powershell
.\setup_autostart.ps1 -Remove
```

> **نکته مهم:** در تنظیمات ویندوز مطمئن شوید گزینه‌ی **Set time zone automatically** (`tzautoupdate`) خاموش است تا ویندوز خودش Timezone تنظیم‌شده را برنگرداند.

---

## نصب افزونه‌ی مرورگر (اختیاری ولی پیشنهادی)

> برای **Timezone** نیازی به افزونه نیست؛ مرورگرها Timezone را مستقیم از ویندوز می‌خوانند (فقط در صورت باز بودن تب قبلی، رفرش یا بازگشایی مرورگر لازم است).
> افزونه برای همگام‌سازی **`navigator.geolocation`** (وقتی سایت اجازه‌ی دسترسی به موقعیت مکانی می‌خواهد) استفاده می‌شود.

### Chrome (دائمی)
1. به آدرس `chrome://extensions` بروید.
2. گزینه‌ی `Developer mode` را روشن کنید.
3. روی `Load unpacked` بزنید و پوشه‌ی `browser/chrome` را انتخاب کنید.

### Firefox
- **موقت (برای تست):** به `about:debugging#/runtime/this-firefox` بروید ← `Load Temporary Add-on...` ← فایل `browser/firefox/manifest.json` را انتخاب کنید.
- **دائمی در Firefox Release:** محتوای پوشه‌ی `browser/firefox` را فشرده (`.zip`) کرده و در [addons.mozilla.org/developers](https://addons.mozilla.org/developers/) به‌صورت **On your own (Unlisted)** آپلود کنید تا فایل `.xpi` امضاشده و دائمی دریافت کنید. *(در Firefox Developer Edition / Nightly بدون امضا نیز قابل نصب دائمی است.)*

---

## امنیت و حریم خصوصی

- سرور محلی به‌صورت سخت‌گیرانه فقط روی `127.0.0.1` اجرا می‌شود و از شبکه بیرونی قابل دسترسی نیست.
- هدر CORS باز (`*`) ارسال نمی‌شود تا وب‌سایت‌ها نتوانند مستقیم به سرویس محلی دسترسی داشته باشند.
- اعتبارسنجی مختصات جغرافیایی (`-90..90` و `-180..180`) و لیست سفید نام Timezoneها قبل از اجرای `tzutil` (بدون `shell=True`) انجام می‌شود.

---

## مجوز (License)

این پروژه تحت مجوز **MIT** منتشر شده است. جزئیات بیشتر در فایل [LICENSE](LICENSE).
