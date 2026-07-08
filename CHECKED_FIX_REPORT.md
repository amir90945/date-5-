# گزارش اصلاح و تست نسخه Railway

این نسخه برای اجرای مستقیم روی Railway آماده شده است و دیگر به import از `app.bot` وابسته نیست.

## اصلاحات انجام‌شده

- ساختار پروژه برای Railway ساده شد؛ فایل اصلی اجرا `bot.py` در ریشه پروژه است.
- خطای احتمالی `ModuleNotFoundError: No module named 'app'` حذف شد.
- تنظیمات CRM ناقص تکمیل شد: `auto_inactive_enabled`, `vip_expiry_days`, `vip_expiry_discount_percent`, `chat_retention_days`.
- عضویت اجباری هر بار به‌صورت زنده با تلگرام بررسی می‌شود، نه فقط از کش دیتابیس.
- بعد از تأیید عضویت اجباری، مسیر ثبت‌نام/قوانین به‌صورت خودکار ادامه پیدا می‌کند.
- ارسال عکس در تیکت پشتیبانی برای تیکت‌های `open`, `waiting_user`, `reviewing` فعال شد.
- ارسال عکس بلافاصله بعد از ساخت تیکت هم درست به تیکت وصل شد.
- کد تخفیف هنگام ثبت رسید فقط `reserved` می‌شود؛ بعد از تأیید رسید `used` و بعد از رد رسید دوباره `active` می‌شود.
- دکمه تکراری بلاک‌شده‌ها در تنظیمات حذف شد.

## تست‌های انجام‌شده

- `python -m compileall`
- `python -m pyflakes`
- تست import با `BOT_TOKEN` و `ADMIN_IDS`
- تست `build_app()` با python-telegram-bot
- تست ساخت دیتابیس SQLite
- تست پلن VIP، تنظیمات پرداخت، تیکت، رسید پرداخت، ادمین و بکاپ

## اجرای Railway

Start Command:

```bash
python bot.py
```

فایل‌های ضروری که باید در ریشه GitHub باشند:

```text
bot.py
config.py
database.py
keyboards.py
moderation.py
requirements.txt
runtime.txt
Procfile
railway.json
.env.example
```
