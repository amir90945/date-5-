import re
from dataclasses import dataclass

# Telegram usernames: @name, t.me/name, telegram.me/name
TELEGRAM_HANDLE_RE = re.compile(r"(?i)(?:^|[\s:])(@[a-zA-Z0-9_]{5,32})(?=$|[\s.,!؟،])")
TELEGRAM_LINK_RE = re.compile(r"(?i)\b(?:https?://)?(?:t\.me|telegram\.me)/[a-zA-Z0-9_]{5,32}\b")

# International / Iranian phone-like numbers. This intentionally prefers safety over permissiveness.
PHONE_RE = re.compile(
    r"(?<!\d)(?:\+?\d[\d\s().\-]{7,}\d)(?!\d)"
)

# Extra Persian/English phrases often used to leak contact info.
CONTACT_WORD_RE = re.compile(
    r"(?i)(ایدی|آیدی|تلگرامم|telegram|whatsapp|واتساپ|شماره|number|phone|contact)"
)


@dataclass
class ContactDetection:
    has_contact: bool
    reason: str = ""


def detect_contact_info(text: str | None) -> ContactDetection:
    if not text:
        return ContactDetection(False)
    normalized = text.strip()
    if TELEGRAM_LINK_RE.search(normalized):
        return ContactDetection(True, "telegram_link")
    if TELEGRAM_HANDLE_RE.search(normalized):
        return ContactDetection(True, "telegram_handle")
    if PHONE_RE.search(normalized):
        return ContactDetection(True, "phone")
    # A weaker check only triggers when a contact word appears with digits or @ around it.
    if CONTACT_WORD_RE.search(normalized) and ("@" in normalized or any(ch.isdigit() for ch in normalized)):
        return ContactDetection(True, "contact_phrase")
    return ContactDetection(False)


def normalize_contact_value(contact_type: str, raw_value: str) -> str:
    value = raw_value.strip()
    if contact_type == "telegram_id":
        if value.startswith("https://t.me/") or value.startswith("http://t.me/"):
            value = value.rsplit("/", 1)[-1]
        if value.startswith("t.me/"):
            value = value.rsplit("/", 1)[-1]
        if not value.startswith("@"):
            value = "@" + value
        if not re.fullmatch(r"@[a-zA-Z0-9_]{5,32}", value):
            raise ValueError("آیدی تلگرام معتبر نیست. نمونه درست: @username")
        return value
    if contact_type == "phone":
        cleaned = re.sub(r"[\s().\-]", "", value)
        if not re.fullmatch(r"\+?\d{8,15}", cleaned):
            raise ValueError("شماره معتبر نیست. نمونه درست: +989121234567")
        return cleaned
    raise ValueError("نوع اطلاعات تماس نامعتبر است.")
