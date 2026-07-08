import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


def _parse_admin_ids(value: str) -> set[int]:
    ids: set[int] = set()
    for item in value.replace(";", ",").split(","):
        item = item.strip()
        if not item:
            continue
        try:
            ids.add(int(item))
        except ValueError:
            raise ValueError(f"ADMIN_IDS contains a non-numeric Telegram user id: {item}")
    return ids


@dataclass(frozen=True)
class Settings:
    bot_token: str = os.getenv("BOT_TOKEN", "").strip()
    admin_ids: set[int] = None  # type: ignore[assignment]
    db_path: str = os.getenv("DB_PATH", "dating_bot.sqlite3")
    profile_approval_required: bool = os.getenv("PROFILE_APPROVAL_REQUIRED", "true").lower() in {"1", "true", "yes", "on"}
    free_daily_likes: int = int(os.getenv("FREE_DAILY_LIKES", "25"))
    vip_daily_likes: int = int(os.getenv("VIP_DAILY_LIKES", "250"))
    free_daily_messages: int = int(os.getenv("FREE_DAILY_MESSAGES", "80"))
    vip_daily_messages: int = int(os.getenv("VIP_DAILY_MESSAGES", "800"))
    support_username: str = os.getenv("SUPPORT_USERNAME", "").strip()

    def __post_init__(self):
        object.__setattr__(self, "admin_ids", _parse_admin_ids(os.getenv("ADMIN_IDS", "")))
        if not self.bot_token:
            raise RuntimeError("BOT_TOKEN is missing. Put it in .env or environment variables.")


settings = Settings()
