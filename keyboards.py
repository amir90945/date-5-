from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton


def main_menu(is_admin: bool = False) -> ReplyKeyboardMarkup:
    rows = [
        [KeyboardButton("🔍 جستجو"), KeyboardButton("👤 پروفایل من")],
        [KeyboardButton("💬 چت‌های من"), KeyboardButton("❤️ لایک‌ها")],
        [KeyboardButton("⭐ VIP"), KeyboardButton("⚙️ تنظیمات")],
        [KeyboardButton("📩 پشتیبانی"), KeyboardButton("📜 قوانین")],
    ]
    if is_admin:
        rows.append([KeyboardButton("🛠 پنل ادمین")])
    return ReplyKeyboardMarkup(rows, resize_keyboard=True)


def admin_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        [
            [KeyboardButton("📊 آمار کلی"), KeyboardButton("👥 مدیریت VIP")],
            [KeyboardButton("👤 مدیریت کاربران"), KeyboardButton("💬 مشاهده چت‌ها")],
            [KeyboardButton("🖼 بررسی پروفایل‌ها"), KeyboardButton("⚠️ گزارش‌ها")],
            [KeyboardButton("🔗 عضویت اجباری"), KeyboardButton("🎟 کد تخفیف")],
            [KeyboardButton("🧩 CRM و اتوماسیون"), KeyboardButton("🎫 تیکت‌ها")],
            [KeyboardButton("📢 پیام همگانی"), KeyboardButton("💳 رسیدهای پرداخت")],
            [KeyboardButton("📦 خروجی دیتابیس"), KeyboardButton("🧑‍💼 مدیریت ادمین‌ها")],
            [KeyboardButton("🏠 منوی اصلی")],
        ],
        resize_keyboard=True,
    )


def accept_rules_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[InlineKeyboardButton("✅ قبول قوانین و تأیید ۱۸+", callback_data="accept_rules")]])


def gender_keyboard(prefix: str = "profile_gender") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("👨 مرد", callback_data=f"{prefix}:مرد"), InlineKeyboardButton("👩 زن", callback_data=f"{prefix}:زن")],
            [InlineKeyboardButton("ترجیح می‌دهم نگویم", callback_data=f"{prefix}:نامشخص")],
        ]
    )


def looking_for_keyboard(prefix: str = "profile_looking") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("👨 مرد", callback_data=f"{prefix}:مرد"), InlineKeyboardButton("👩 زن", callback_data=f"{prefix}:زن")],
            [InlineKeyboardButton("همه", callback_data=f"{prefix}:همه")],
        ]
    )


def filter_gender_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("پیش‌فرض پروفایل", callback_data="filter_gender:default")],
            [InlineKeyboardButton("👨 مرد", callback_data="filter_gender:مرد"), InlineKeyboardButton("👩 زن", callback_data="filter_gender:زن")],
            [InlineKeyboardButton("همه", callback_data="filter_gender:همه")],
        ]
    )


def yes_no_keyboard(prefix: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("✅ بله", callback_data=f"{prefix}:1"), InlineKeyboardButton("❌ نه", callback_data=f"{prefix}:0")],
        ]
    )


def skip_photo_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[InlineKeyboardButton("رد کردن عکس فعلاً", callback_data="skip_photo")]])




def admin_photo_review(request_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("✅ تأیید عکس", callback_data=f"admin_photo_approve:{request_id}")],
            [InlineKeyboardButton("❌ رد عکس", callback_data=f"admin_photo_reject:{request_id}")],
        ]
    )


def profile_actions(candidate_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("❤️ لایک", callback_data=f"like:{candidate_id}"), InlineKeyboardButton("❌ رد", callback_data=f"skip:{candidate_id}")],
            [InlineKeyboardButton("⚠️ گزارش", callback_data=f"report:{candidate_id}"), InlineKeyboardButton("🚫 بلاک", callback_data=f"block:{candidate_id}")],
            [InlineKeyboardButton("➡️ بعدی", callback_data="browse_next")],
        ]
    )


def incoming_like_actions(liker_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("❤️ لایک متقابل و مچ", callback_data=f"like_back:{liker_id}"), InlineKeyboardButton("❌ رد", callback_data=f"skip:{liker_id}")],
            [InlineKeyboardButton("⚠️ گزارش", callback_data=f"report:{liker_id}"), InlineKeyboardButton("🚫 بلاک", callback_data=f"block:{liker_id}")],
        ]
    )


def chat_controls(chat_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🔐 ارسال آیدی/شماره از طریق ربات", callback_data=f"contact_start:{chat_id}")],
            [InlineKeyboardButton("⚠️ گزارش", callback_data=f"chat_report:{chat_id}"), InlineKeyboardButton("🚫 بلاک", callback_data=f"chat_block:{chat_id}")],
            [InlineKeyboardButton("❌ پایان چت", callback_data=f"chat_end:{chat_id}")],
        ]
    )


def contact_type_keyboard(chat_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("آیدی تلگرام", callback_data=f"contact_type:{chat_id}:telegram_id")],
            [InlineKeyboardButton("شماره موبایل", callback_data=f"contact_type:{chat_id}:phone")],
            [InlineKeyboardButton("لغو", callback_data=f"open_chat:{chat_id}")],
        ]
    )


def contact_consent_keyboard(request_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("✅ قبول و نمایش", callback_data=f"contact_accept:{request_id}")],
            [InlineKeyboardButton("❌ رد درخواست", callback_data=f"contact_reject:{request_id}")],
        ]
    )


def settings_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("✏️ ویرایش پروفایل", callback_data="settings_edit_profile")],
            [InlineKeyboardButton("🔎 فیلتر جستجو", callback_data="settings_filters")],
            [InlineKeyboardButton("🚫 بلاک‌شده‌ها", callback_data="settings_blocks")],
            [InlineKeyboardButton("⏸ غیرفعال/فعال کردن پروفایل", callback_data="settings_toggle_profile")],
            [InlineKeyboardButton("🗑 حذف حساب", callback_data="settings_delete_account")],
            [InlineKeyboardButton("📜 قوانین و حریم خصوصی", callback_data="settings_privacy")],
        ]
    )


def edit_profile_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("نام مستعار", callback_data="edit_field:nickname"), InlineKeyboardButton("سن", callback_data="edit_field:age")],
            [InlineKeyboardButton("جنسیت", callback_data="edit_gender_menu"), InlineKeyboardButton("دنبال چه کسی", callback_data="edit_looking_menu")],
            [InlineKeyboardButton("شهر", callback_data="edit_field:city"), InlineKeyboardButton("هدف", callback_data="edit_field:goal")],
            [InlineKeyboardButton("علایق", callback_data="edit_field:interests"), InlineKeyboardButton("بیو", callback_data="edit_field:bio")],
            [InlineKeyboardButton("عکس پروفایل", callback_data="edit_photo")],
            [InlineKeyboardButton("🔙 برگشت", callback_data="settings_back")],
        ]
    )


def filter_settings_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("جنسیت", callback_data="filter_gender_menu"), InlineKeyboardButton("شهر", callback_data="filter_field:city")],
            [InlineKeyboardButton("حداقل سن", callback_data="filter_field:min_age"), InlineKeyboardButton("حداکثر سن", callback_data="filter_field:max_age")],
            [InlineKeyboardButton("فقط عکس‌دار", callback_data="filter_with_photo_menu"), InlineKeyboardButton("فقط آنلاین", callback_data="filter_online_menu")],
            [InlineKeyboardButton("♻️ حذف همه فیلترها", callback_data="filter_reset")],
            [InlineKeyboardButton("🔙 برگشت", callback_data="settings_back")],
        ]
    )


def block_list_keyboard(blocks) -> InlineKeyboardMarkup:
    rows = []
    for block in blocks[:20]:
        rows.append([InlineKeyboardButton(f"✅ آزاد کردن {block['blocked_name'] or block['blocked_id']}", callback_data=f"unblock:{block['blocked_id']}")])
    rows.append([InlineKeyboardButton("🔙 برگشت", callback_data="settings_back")])
    return InlineKeyboardMarkup(rows)


def delete_confirm_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🗑 بله، حذف کامل حساب", callback_data="delete_confirm")],
            [InlineKeyboardButton("لغو", callback_data="settings_back")],
        ]
    )


def admin_vip_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("➕ VIP کردن کاربر", callback_data="admin_vip_add")],
            [InlineKeyboardButton("➖ حذف VIP کاربر", callback_data="admin_vip_remove")],
            [InlineKeyboardButton("📋 پلن‌های VIP", callback_data="admin_plan_list")],
            [InlineKeyboardButton("➕ ساخت پلن جدید", callback_data="admin_plan_add")],
            [InlineKeyboardButton("💳 تنظیمات پرداخت", callback_data="payment_settings")],
            [InlineKeyboardButton("🧾 رسیدهای پرداخت", callback_data="payment_receipts")],
        ]
    )


def admin_vip_plans_keyboard(plans) -> InlineKeyboardMarkup:
    rows = []
    for plan in plans:
        status = "✅" if plan["is_active"] else "⛔"
        rows.append([InlineKeyboardButton(f"{status} {plan['title']} | {plan['days']} روز | {float(plan['price_usdt'] or 0):g} USDT | {float(plan['price_trx'] or 0):g} TRX", callback_data=f"admin_plan_manage:{plan['id']}")])
    rows.append([InlineKeyboardButton("➕ ساخت پلن جدید", callback_data="admin_plan_add")])
    rows.append([InlineKeyboardButton("🔙 برگشت", callback_data="admin_vip_back")])
    return InlineKeyboardMarkup(rows)


def admin_vip_plan_manage_keyboard(plan_id: int, is_active: bool = True) -> InlineKeyboardMarkup:
    active_text = "⛔ غیرفعال کردن" if is_active else "✅ فعال کردن"
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("✏️ قیمت تومان", callback_data=f"admin_plan_edit_price:{plan_id}")],
            [InlineKeyboardButton("💵 قیمت USDT", callback_data=f"admin_plan_edit_usdt:{plan_id}"), InlineKeyboardButton("🔺 قیمت TRX", callback_data=f"admin_plan_edit_trx:{plan_id}")],
            [InlineKeyboardButton("🗓 تغییر مدت", callback_data=f"admin_plan_edit_days:{plan_id}")],
            [InlineKeyboardButton("📝 تغییر اسم", callback_data=f"admin_plan_edit_title:{plan_id}")],
            [InlineKeyboardButton(active_text, callback_data=f"admin_plan_toggle:{plan_id}")],
            [InlineKeyboardButton("🗑 حذف پلن", callback_data=f"admin_plan_delete:{plan_id}")],
            [InlineKeyboardButton("🔙 لیست پلن‌ها", callback_data="admin_plan_list")],
        ]
    )


def admin_select_vip_plan_keyboard(plans, target_user_id: int) -> InlineKeyboardMarkup:
    rows = []
    for plan in plans:
        rows.append([InlineKeyboardButton(f"{plan['title']} | {plan['days']} روز | {float(plan['price_usdt'] or 0):g} USDT | {float(plan['price_trx'] or 0):g} TRX", callback_data=f"admin_vip_apply_plan:{target_user_id}:{plan['id']}")])
    rows.append([InlineKeyboardButton("✍️ مدت دلخواه", callback_data=f"admin_vip_apply_custom:{target_user_id}")])
    rows.append([InlineKeyboardButton("🔙 برگشت", callback_data="admin_vip_back")])
    return InlineKeyboardMarkup(rows)


def user_vip_plans_keyboard(plans) -> InlineKeyboardMarkup:
    rows = []
    for plan in plans:
        rows.append([InlineKeyboardButton(f"⭐ {plan['title']} - {float(plan['price_usdt'] or 0):g} USDT / {float(plan['price_trx'] or 0):g} TRX", callback_data=f"vip_info:{plan['id']}")])
    return InlineKeyboardMarkup(rows)


def admin_profile_review(profile_user_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("✅ تأیید", callback_data=f"admin_profile_approve:{profile_user_id}")],
            [InlineKeyboardButton("❌ رد", callback_data=f"admin_profile_reject:{profile_user_id}")],
        ]
    )


def admin_chat_keyboard(chat_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🔄 آخرین پیام‌ها", callback_data=f"admin_chat_view:{chat_id}")],
            [InlineKeyboardButton("🧾 خروجی TXT", callback_data=f"admin_chat_export:{chat_id}")],
        ]
    )


def admin_user_keyboard(user_id: int, is_banned: bool, is_vip: bool) -> InlineKeyboardMarkup:
    ban_text = "✅ آزاد کردن از بن" if is_banned else "🚫 بن دائم"
    vip_text = "➖ حذف VIP" if is_vip else "➕ VIP کردن"
    vip_callback = f"admin_user_remove_vip:{user_id}" if is_vip else f"admin_user_add_vip:{user_id}"
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton(ban_text, callback_data=f"admin_user_toggle_ban:{user_id}"), InlineKeyboardButton(vip_text, callback_data=vip_callback)],
            [InlineKeyboardButton("💬 چت‌های کاربر", callback_data=f"admin_user_chats:{user_id}"), InlineKeyboardButton("🖼 حذف پروفایل", callback_data=f"admin_user_delete_profile:{user_id}")],
            [InlineKeyboardButton("➕ اعتماد", callback_data=f"admin_user_trust_plus:{user_id}"), InlineKeyboardButton("➖ اعتماد", callback_data=f"admin_user_trust_minus:{user_id}")],
            [InlineKeyboardButton("🗑 حذف کامل حساب", callback_data=f"admin_user_delete_account:{user_id}")],
        ]
    )


def admin_reports_keyboard(reports) -> InlineKeyboardMarkup:
    rows = []
    for report in reports[:20]:
        rows.append([InlineKeyboardButton(f"گزارش #{report['id']} | متخلف: {report['reported_name'] or report['reported_id']}", callback_data=f"admin_report_view:{report['id']}")])
    return InlineKeyboardMarkup(rows)


def admin_report_actions(report_id: int, reported_id: int, chat_id: int | None) -> InlineKeyboardMarkup:
    rows = []
    if chat_id:
        rows.append([InlineKeyboardButton("💬 مشاهده چت مربوطه", callback_data=f"admin_chat_view:{chat_id}")])
    rows.append([InlineKeyboardButton("🚫 بن متخلف و بستن گزارش", callback_data=f"admin_report_ban:{report_id}:{reported_id}")])
    rows.append([InlineKeyboardButton("✅ بستن گزارش", callback_data=f"admin_report_resolve:{report_id}"), InlineKeyboardButton("❌ نادیده گرفتن", callback_data=f"admin_report_ignore:{report_id}")])
    return InlineKeyboardMarkup(rows)


# ---------------- v1.3 marketing / CRM keyboards ----------------
def required_join_user_keyboard(channels) -> InlineKeyboardMarkup:
    rows = []
    for ch in channels:
        rows.append([InlineKeyboardButton(f"📢 عضویت در {ch['title']}", url=ch['invite_link'])])
    rows.append([InlineKeyboardButton("✅ عضو شدم، بررسی کن", callback_data="required_join_check")])
    return InlineKeyboardMarkup(rows)


def admin_required_join_keyboard(channels) -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton("➕ افزودن لینک/کانال", callback_data="admin_join_add")]]
    for ch in channels[:30]:
        status = "✅" if ch["is_active"] else "⛔"
        rows.append([InlineKeyboardButton(f"{status} {ch['title']} | عضویت: {ch['verified_count']}", callback_data=f"admin_join_stats:{ch['id']}")])
        rows.append([
            InlineKeyboardButton("فعال/غیرفعال", callback_data=f"admin_join_toggle:{ch['id']}"),
            InlineKeyboardButton("🗑 حذف", callback_data=f"admin_join_delete:{ch['id']}"),
        ])
    return InlineKeyboardMarkup(rows)


def admin_discounts_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("👤 کد برای کاربر مشخص", callback_data="discount_user_start")],
            [InlineKeyboardButton("🎲 کد رندوم برای چند کاربر", callback_data="discount_random_start")],
            [InlineKeyboardButton("😴 کد برای کاربران غیرفعال", callback_data="discount_inactive_start")],
            [InlineKeyboardButton("📋 آخرین کدها", callback_data="discount_list")],
        ]
    )


def discount_percent_keyboard(prefix: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("۵٪", callback_data=f"{prefix}:5"), InlineKeyboardButton("۱۰٪", callback_data=f"{prefix}:10"), InlineKeyboardButton("۲۰٪", callback_data=f"{prefix}:20")]]
    )


def crm_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("📊 داشبورد CRM", callback_data="crm_dashboard")],
            [InlineKeyboardButton("😴 کاربران غیرفعال", callback_data="crm_inactive"), InlineKeyboardButton("🔥 بیشترین لایک", callback_data="crm_top_liked")],
            [InlineKeyboardButton("🆕 کاربران جدید", callback_data="crm_recent_users"), InlineKeyboardButton("🧩 ثبت‌نام ناقص", callback_data="crm_incomplete")],
            [InlineKeyboardButton("⏳ VIP نزدیک پایان", callback_data="crm_vip_expiring"), InlineKeyboardButton("⌛ VIP تمام‌شده", callback_data="crm_vip_expired")],
            [InlineKeyboardButton("⚙️ تنظیمات اتوماسیون", callback_data="crm_settings")],
            [InlineKeyboardButton("🚀 اجرای کمپین کاربران غیرفعال", callback_data="crm_run_inactive_discount")],
            [InlineKeyboardButton("🧹 پاکسازی چت‌های قدیمی", callback_data="crm_cleanup_chats")],
        ]
    )


def automation_settings_keyboard(settings: dict) -> InlineKeyboardMarkup:
    enabled = settings.get("auto_like_reward_enabled", "1") == "1"
    inactive_enabled = settings.get("auto_inactive_enabled", "0") == "1"
    toggle_text = "⛔ خاموش کردن جایزه لایک" if enabled else "✅ روشن کردن جایزه لایک"
    inactive_text = "⛔ خاموش کردن اتوماسیون غیرفعال‌ها" if inactive_enabled else "✅ روشن کردن اتوماسیون غیرفعال‌ها"
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("تغییر روز غیرفعالی", callback_data="crm_set_inactive_days")],
            [InlineKeyboardButton("تغییر درصد کد غیرفعال‌ها", callback_data="crm_set_inactive_percent")],
            [InlineKeyboardButton("تغییر حد لایک جایزه", callback_data="crm_set_like_threshold")],
            [InlineKeyboardButton("تغییر درصد جایزه لایک", callback_data="crm_set_like_percent")],
            [InlineKeyboardButton("تغییر روز هشدار پایان VIP", callback_data="crm_set_vip_expiry_days")],
            [InlineKeyboardButton("تغییر روز نگهداری چت", callback_data="crm_set_chat_retention_days")],
            [InlineKeyboardButton(toggle_text, callback_data="crm_toggle_like_auto")],
            [InlineKeyboardButton(inactive_text, callback_data="crm_toggle_inactive_auto")],
        ]
    )


# ---------------- v1.4 payment and support keyboards ----------------
def payment_settings_keyboard(settings: dict | None = None) -> InlineKeyboardMarkup:
    settings = settings or {}
    def toggle_label(key: str, title: str) -> str:
        return ("✅ " if settings.get(key, "1") == "1" else "⛔ ") + title
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton(toggle_label("card_enabled", "کارت فعال/غیرفعال"), callback_data="payment_toggle:card")],
            [InlineKeyboardButton(toggle_label("usdt_trc20_enabled", "USDT/TRC20 فعال/غیرفعال"), callback_data="payment_toggle:usdt_trc20")],
            [InlineKeyboardButton(toggle_label("trx_enabled", "TRX فعال/غیرفعال"), callback_data="payment_toggle:trx")],
            [InlineKeyboardButton("💳 شماره کارت", callback_data="payment_set:card_number"), InlineKeyboardButton("👤 صاحب کارت", callback_data="payment_set:card_holder")],
            [InlineKeyboardButton("🟢 ولت USDT TRC20", callback_data="payment_set:usdt_trc20_wallet")],
            [InlineKeyboardButton("🔺 ولت TRX", callback_data="payment_set:trx_wallet")],
            [InlineKeyboardButton("📝 توضیح پرداخت", callback_data="payment_set:payment_note")],
            [InlineKeyboardButton("🧾 رسیدهای پرداخت", callback_data="payment_receipts")],
        ]
    )


def payment_methods_keyboard(plan_id: int, settings: dict | None = None, include_receipt: bool = True) -> InlineKeyboardMarkup:
    settings = settings or {"card_enabled": "1", "usdt_trc20_enabled": "1", "trx_enabled": "1"}
    rows = []
    if settings.get("card_enabled", "1") == "1":
        rows.append([InlineKeyboardButton("💳 کارت به کارت", callback_data=f"pay_method:{plan_id}:card")])
    if settings.get("usdt_trc20_enabled", "1") == "1":
        rows.append([InlineKeyboardButton("🟢 تتر USDT روی TRC20", callback_data=f"pay_method:{plan_id}:usdt_trc20")])
    if settings.get("trx_enabled", "1") == "1":
        rows.append([InlineKeyboardButton("🔺 ترون TRX", callback_data=f"pay_method:{plan_id}:trx")])
    rows.append([InlineKeyboardButton("🎟 وارد کردن کد تخفیف", callback_data=f"pay_discount:{plan_id}")])
    if include_receipt:
        rows.append([InlineKeyboardButton("🎫 ثبت رسید در تیکت پشتیبانی", callback_data=f"support_new_category_payment:{plan_id}")])
    if not rows:
        rows = [[InlineKeyboardButton("در حال حاضر روش پرداخت فعالی وجود ندارد", callback_data="noop")]]
    return InlineKeyboardMarkup(rows)


def payment_receipts_keyboard(rows) -> InlineKeyboardMarkup:
    keyboard = []
    for r in rows[:20]:
        keyboard.append([InlineKeyboardButton(f"رسید #{r['id']} | کاربر {r['user_id']} | {r['payment_method']}", callback_data=f"payment_receipt:{r['id']}")])
    return InlineKeyboardMarkup(keyboard or [[InlineKeyboardButton("رسیدی نیست", callback_data="noop")]])


def payment_receipt_actions(receipt_id: int, user_id: int, plan_id: int | None) -> InlineKeyboardMarkup:
    rows = []
    if plan_id:
        rows.append([InlineKeyboardButton("✅ تأیید رسید و فعال‌سازی VIP", callback_data=f"payment_approve:{receipt_id}")])
    rows.append([InlineKeyboardButton("❌ رد رسید", callback_data=f"payment_reject:{receipt_id}")])
    rows.append([InlineKeyboardButton("👤 مدیریت کاربر", callback_data=f"admin_user_view:{user_id}")])
    return InlineKeyboardMarkup(rows)


def support_home_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("🎫 ساخت تیکت جدید", callback_data="support_new")],
            [InlineKeyboardButton("📋 تیکت‌های من", callback_data="support_my")],
        ]
    )


def support_categories_keyboard(categories) -> InlineKeyboardMarkup:
    rows = []
    for cat in categories[:20]:
        rows.append([InlineKeyboardButton(cat["title"], callback_data=f"support_category:{cat['id']}")])
    rows.append([InlineKeyboardButton("🔙 برگشت", callback_data="support_home")])
    return InlineKeyboardMarkup(rows)


def user_tickets_keyboard(tickets) -> InlineKeyboardMarkup:
    rows = []
    for t in tickets[:20]:
        status = "باز" if t["status"] == "open" else "بسته"
        rows.append([InlineKeyboardButton(f"#{t['id']} | {t['category_title'] or '-'} | {status}", callback_data=f"support_view:{t['id']}")])
    rows.append([InlineKeyboardButton("🎫 تیکت جدید", callback_data="support_new")])
    return InlineKeyboardMarkup(rows)


def ticket_user_actions(ticket_id: int, status: str) -> InlineKeyboardMarkup:
    rows = []
    if status in {"open", "waiting_user"}:
        rows.append([InlineKeyboardButton("✍️ پاسخ متنی", callback_data=f"support_user_reply:{ticket_id}"), InlineKeyboardButton("🖼 ارسال عکس", callback_data=f"support_user_photo:{ticket_id}")])
    rows.append([InlineKeyboardButton("🔙 تیکت‌های من", callback_data="support_my")])
    return InlineKeyboardMarkup(rows)


def admin_tickets_keyboard(tickets) -> InlineKeyboardMarkup:
    rows = []
    for t in tickets[:30]:
        status = "باز" if t["status"] == "open" else "بسته"
        rows.append([InlineKeyboardButton(f"#{t['id']} | {t['category_title'] or '-'} | {status} | کاربر {t['user_id']}", callback_data=f"admin_ticket_view:{t['id']}")])
    rows.append([InlineKeyboardButton("⚙️ دسته‌بندی‌ها", callback_data="admin_ticket_categories")])
    return InlineKeyboardMarkup(rows)


def admin_ticket_actions(ticket_id: int, status: str, user_id: int) -> InlineKeyboardMarkup:
    rows = []
    if status != "closed":
        rows.append([InlineKeyboardButton("✍️ پاسخ متنی", callback_data=f"admin_ticket_reply:{ticket_id}"), InlineKeyboardButton("🖼 پاسخ عکس", callback_data=f"admin_ticket_photo:{ticket_id}")])
        rows.append([
            InlineKeyboardButton("در حال بررسی", callback_data=f"admin_ticket_status:{ticket_id}:reviewing"),
            InlineKeyboardButton("منتظر کاربر", callback_data=f"admin_ticket_status:{ticket_id}:waiting_user"),
        ])
        rows.append([InlineKeyboardButton("✅ بستن تیکت", callback_data=f"admin_ticket_status:{ticket_id}:closed")])
    else:
        rows.append([InlineKeyboardButton("🔓 باز کردن دوباره", callback_data=f"admin_ticket_status:{ticket_id}:open")])
    rows.append([
        InlineKeyboardButton("اولویت کم", callback_data=f"admin_ticket_priority:{ticket_id}:low"),
        InlineKeyboardButton("فوری", callback_data=f"admin_ticket_priority:{ticket_id}:urgent"),
    ])
    rows.append([InlineKeyboardButton("📝 یادداشت داخلی", callback_data=f"admin_ticket_note:{ticket_id}")])
    rows.append([InlineKeyboardButton("👤 مدیریت کاربر", callback_data=f"admin_user_view:{user_id}")])
    return InlineKeyboardMarkup(rows)


def admin_ticket_categories_keyboard(categories) -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton("➕ افزودن دسته", callback_data="admin_ticket_category_add")]]
    for cat in categories[:30]:
        status = "✅" if cat["is_active"] else "⛔"
        rows.append([InlineKeyboardButton(f"{status} {cat['title']}", callback_data=f"admin_ticket_category_toggle:{cat['id']}")])
    return InlineKeyboardMarkup(rows)


# ---------------- v1.8 admin access management keyboards ----------------
ADMIN_PERMISSION_LABELS = {
    "stats": "📊 آمار کلی",
    "vip": "👥 مدیریت VIP و پلن‌ها",
    "payments": "💳 پرداخت و رسیدها",
    "users": "👤 مدیریت کاربران",
    "chats": "💬 مشاهده چت‌ها",
    "profiles": "🖼 بررسی پروفایل‌ها و عکس‌ها",
    "reports": "⚠️ گزارش‌ها",
    "required_join": "🔗 عضویت اجباری",
    "discounts": "🎟 کد تخفیف",
    "crm": "🧩 CRM و اتوماسیون",
    "tickets": "🎫 تیکت‌ها",
    "broadcast": "📢 پیام همگانی",
    "export": "📦 خروجی دیتابیس",
    "admins": "🧑‍💼 مدیریت ادمین‌ها",
}


def admin_access_home_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("➕ افزودن ادمین", callback_data="admin_access_add")],
            [InlineKeyboardButton("📋 لیست ادمین‌ها", callback_data="admin_access_list")],
            [InlineKeyboardButton("📝 آخرین تغییرات دسترسی", callback_data="admin_access_logs")],
        ]
    )


def admin_access_list_keyboard(admins) -> InlineKeyboardMarkup:
    rows = []
    for a in admins[:50]:
        badge = "👑" if a.get("is_owner") else "🛡" if a.get("is_admin") else "کاربر"
        name = a.get("first_name") or a.get("username") or a.get("tg_id")
        rows.append([InlineKeyboardButton(f"{badge} {name} | {a.get('tg_id')}", callback_data=f"admin_access_view:{a.get('tg_id')}")])
    rows.append([InlineKeyboardButton("➕ افزودن ادمین", callback_data="admin_access_add")])
    return InlineKeyboardMarkup(rows)


def admin_access_detail_keyboard(admin_id: int, permissions: set[str] | list[str], is_owner: bool = False) -> InlineKeyboardMarkup:
    perms = set(permissions or [])
    rows = []
    if not is_owner:
        rows.append([
            InlineKeyboardButton("✅ دادن همه دسترسی‌ها", callback_data=f"admin_access_all:{admin_id}:grant"),
            InlineKeyboardButton("⛔ گرفتن همه دسترسی‌ها", callback_data=f"admin_access_all:{admin_id}:revoke"),
        ])
        for key, label in ADMIN_PERMISSION_LABELS.items():
            status = "✅" if key in perms else "⛔"
            rows.append([InlineKeyboardButton(f"{status} {label}", callback_data=f"admin_access_toggle:{admin_id}:{key}")])
        rows.append([InlineKeyboardButton("🗑 حذف از ادمین‌ها", callback_data=f"admin_access_remove:{admin_id}")])
    rows.append([InlineKeyboardButton("📋 برگشت به لیست ادمین‌ها", callback_data="admin_access_list")])
    return InlineKeyboardMarkup(rows)
