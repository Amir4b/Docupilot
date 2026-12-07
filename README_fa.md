<p align="center"><img src="assets/banner.jpg" alt="Docupilot Banner" width="100%"></p>

[English](README.md) | [فارسی](README_fa.md)

# Docupilot

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Pytest](https://img.shields.io/badge/Testing-Pytest%20%7C%20Unittest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**Docupilot** یک ابزار توسعه‌دهنده برای تولید خودکار **مستندات Markdown**، **تست‌های واحد خودترمیم (Self-Healing Unit Tests)** و **بررسی کد (Code Review)** برای ماژول‌های پایتون است که هم از طریق **رابط وب Streamlit** و هم از طریق **خط فرمان (CLI)** قابل استفاده است.

این ابزار با هر سرویس‌دهنده‌ی سازگار با استاندارد OpenAI کار می‌کند و از هر دو حالت **مدل‌های محلی** (LM Studio / Ollama) و **APIهای ابری** (به‌صورت پیش‌فرض Cerebras) پشتیبانی می‌کند.

---

## ویژگی‌های کلیدی

- **تولید مستندات دوزبانه (`en` / `fa`):** ساخت فایل‌های ساختاریافته `README_<module>.md` (شامل معرفی کلی، توابع و مثال‌های کاربردی) به زبان انگلیسی یا فارسی، همراه با پشتیبانی کامل از چیدمان راست‌به‌چپ (فونت `Vazirmatn` و نمایش چپ‌به‌راست بلوک‌های کد) در رابط وب.
- **تست‌های واحد خودترمیم (Self-Healing):** نوشتن خودکار تست‌های `pytest` (یا `unittest`)، اجرای آن‌ها در یک پردازش مجزا، دریافت خروجی خطا و ارسال مجدد خطاها به مدل برای اصلاح خودکار تست‌های ناموفق (تا ۲ مرتبه تلاش مجدد).
- **بررسی خودکار کد (Code Review):** تولید فایل `REVIEW_<module>.md` شامل باگ‌های احتمالی و حالات مرزی، پیشنهادهای بهبود کیفیت کد و تحلیل پیچیدگی زمانی و فضایی.
- **معماری دوحالته و ایزوله‌سازی پراکسی:**
  - جابه‌جایی سریع بین حالت `local` (سرورهای محلی مثل LM Studio) و `api` (سرویس‌های ابری مثل Cerebras).
  - نادیده گرفتن خودکار پراکسی سیستم (`trust_env = False`) در حالت `local` برای جلوگیری از خطای اتصال به `localhost` و پشتیبانی از `HTTP_PROXY` و `HTTPS_PROXY` اختصاصی در حالت `api`.
- **رابط کاربری تعاملی Streamlit:**
  - نمایش آمار کلی فایل (تعداد خطوط، توابع و کلاس‌ها) به همراه پیش‌نمایش کد.
  - امکان تنظیم `Temperature`، `Max Tokens`، دستورالعمل سفارشی (Custom Prompt) و نام فایل خروجی.
  - دانلود تکی هر خروجی یا دریافت یکجای تمام فایل‌ها در قالب یک فایل `.zip`.

---

## چرخه خودترمیم تست‌ها (Self-Healing Loop)

```text
Python File ──► LLM generates pytest suite ──► Run pytest locally
                                                     │
                        ┌──── Pass ◄─────────────────┴─────────────────► Fail
                        ▼                                                 │
             Save verified tests                      Feed traceback + code back to LLM
                                                                          │
                                                         Retry (up to 2 auto-fix attempts)
```

---

## ساختار پروژه

```text
Docupilot/
├── app.py                   # رابط کاربری وب Streamlit
├── Docupilot.py             # هسته اصلی (کلاینت LLM، حلقه خودترمیم و CLI)
├── style.css                # استایل اختصاصی، فونت‌های Inter/Vazirmatn و قوانین RTL
├── requirements.txt         # وابستگی‌های پایتون
├── run.bat                  # اسکریپت اجرای سریع در ویندوز
├── .env.example             # الگوی متغیرهای محیطی
├── .streamlit/
│   └── config.toml          # تنظیمات ظاهری و پیکربندی Streamlit
└── examples/
    └── calculator.py        # فایل نمونه پایتون برای تست سریع
```

---

## نصب و پیکربندی

### ۱. کلون کردن مخزن
```bash
git clone https://github.com/Amir4b/Docupilot.git
cd Docupilot
```

### ۲. نصب وابستگی‌ها
```bash
pip install -r requirements.txt
```

### ۳. تنظیم فایل `.env`
یک کپی از `.env.example` با نام `.env` بسازید و مقادیر مورد نظر خود را وارد کنید:
```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

### متغیرهای محیطی

| متغیر | مقدار پیش‌فرض | توضیحات |
| :--- | :--- | :--- |
| `MODE` | `local` | حالت پیش‌فرض اجرا: `local` یا `api` |
| `API_KEY` | — | کلید API سرویس‌دهنده ابری (در حالت `api` الزامی است) |
| `API_BASE_URL` | `https://api.cerebras.ai/v1/chat/completions` | آدرس Endpoint ابری سازگار با OpenAI |
| `API_MODEL` | `qwen-3.8-27b` | شناسه مدل ابری |
| `LOCAL_BASE_URL` | `http://localhost:1234/v1/chat/completions` | آدرس سرور استنتاج محلی (LM Studio / Ollama) |
| `LOCAL_MODEL` | *(خالی)* | نام مدل محلی (در LM Studio اختیاری است) |
| `LOCAL_API_KEY` | *(خالی)* | توکن اختیاری برای سرور محلی |
| `REQUEST_TIMEOUT` | `120` | حداکثر زمان انتظار پاسخ درخواست (بر حسب ثانیه) |
| `REASONING_EFFORT` | `none` | تنظیم سطح استدلال برای مدل‌های Qwen / GPT-OSS در حالت `api` |
| `USE_SYSTEM_PROXY` | `true` | در صورت تنظیم روی `false`، پراکسی سیستم در حالت `api` نادیده گرفته می‌شود |
| `HTTP_PROXY` / `HTTPS_PROXY` | — | آدرس پراکسی اختیاری برای حالت `api` |

---

## نحوه استفاده

### رابط وب Streamlit
```bash
streamlit run app.py
```
در ویندوز می‌توانید مستقیماً فایل `run.bat` را نیز اجرا کنید.

1. یک فایل `.py` آپلود کنید (به‌عنوان مثال `examples/calculator.py`).
2. از منوی کناری، **Mode** (`local` یا `api`)، **Doc Language** (`en` یا `fa`) و پارامترهای تولید را انتخاب کنید.
3. روی دکمه **Generate** کلیک کنید تا مستندات، تست‌های واحد و بررسی کد ساخته شوند.
4. خروجی‌ها را در تب‌های جداگانه مشاهده کنید یا همه را به‌صورت یک فایل `.zip` دانلود نمایید.

### خط فرمان (CLI)
```bash
# اجرا با MODE پیش‌فرض از فایل .env (خروجی انگلیسی)
python Docupilot.py examples/calculator.py

# تعیین صریح حالت اجرا و زبان مستندات
python Docupilot.py examples/calculator.py --mode api --lang fa
```

فایل‌های تولیدشده در پوشه `<module_name>_output/` ذخیره می‌شوند:
- `README_<name>.md`
- `test_<module>.py`
- `REVIEW_<name>.md` *(از طریق رابط وب)*

---

## لایسنس

این پروژه متن‌باز است و تحت [لایسنس MIT](LICENSE) منتشر شده است.