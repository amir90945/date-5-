from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from shutil import copy2
from threading import Lock
from typing import Any, Iterable

UTC = timezone.utc


def now_iso() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()


class Database:
    def __init__(self, path: str):
        self.path = path
        db_path = Path(path)
        if db_path.parent != Path('.'):
            db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = Lock()
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")
        self._conn.execute("PRAGMA journal_mode = WAL")

    @contextmanager
    def tx(self):
        with self._lock:
            try:
                yield self._conn
                self._conn.commit()
            except Exception:
                self._conn.rollback()
                raise

    def init(self, admin_ids: Iterable[int]) -> None:
        with self.tx() as con:
            con.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    tg_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    is_admin INTEGER DEFAULT 0,
                    vip_until TEXT,
                    is_banned INTEGER DEFAULT 0,
                    trust_score INTEGER DEFAULT 50,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    last_active TEXT
                );

                CREATE TABLE IF NOT EXISTS profiles (
                    user_id INTEGER PRIMARY KEY REFERENCES users(tg_id) ON DELETE CASCADE,
                    nickname TEXT,
                    age INTEGER,
                    gender TEXT,
                    looking_for TEXT,
                    city TEXT,
                    goal TEXT,
                    interests TEXT,
                    bio TEXT,
                    photo_file_id TEXT,
                    status TEXT DEFAULT 'draft',
                    updated_at TEXT
                );

                CREATE TABLE IF NOT EXISTS profile_photo_requests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL REFERENCES users(tg_id) ON DELETE CASCADE,
                    file_id TEXT NOT NULL,
                    request_type TEXT DEFAULT 'profile',
                    status TEXT DEFAULT 'pending',
                    created_at TEXT NOT NULL,
                    reviewed_by INTEGER,
                    reviewed_at TEXT,
                    result_note TEXT
                );

                CREATE TABLE IF NOT EXISTS user_filters (
                    user_id INTEGER PRIMARY KEY REFERENCES users(tg_id) ON DELETE CASCADE,
                    gender TEXT DEFAULT 'default',
                    city TEXT,
                    min_age INTEGER,
                    max_age INTEGER,
                    with_photo INTEGER DEFAULT 0,
                    online_only INTEGER DEFAULT 0,
                    updated_at TEXT
                );

                CREATE TABLE IF NOT EXISTS likes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    from_user_id INTEGER NOT NULL REFERENCES users(tg_id) ON DELETE CASCADE,
                    to_user_id INTEGER NOT NULL REFERENCES users(tg_id) ON DELETE CASCADE,
                    created_at TEXT NOT NULL,
                    UNIQUE(from_user_id, to_user_id)
                );

                CREATE TABLE IF NOT EXISTS skips (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    from_user_id INTEGER NOT NULL REFERENCES users(tg_id) ON DELETE CASCADE,
                    to_user_id INTEGER NOT NULL REFERENCES users(tg_id) ON DELETE CASCADE,
                    created_at TEXT NOT NULL,
                    UNIQUE(from_user_id, to_user_id)
                );

                CREATE TABLE IF NOT EXISTS matches (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user1_id INTEGER NOT NULL REFERENCES users(tg_id) ON DELETE CASCADE,
                    user2_id INTEGER NOT NULL REFERENCES users(tg_id) ON DELETE CASCADE,
                    status TEXT DEFAULT 'active',
                    created_at TEXT NOT NULL,
                    UNIQUE(user1_id, user2_id)
                );

                CREATE TABLE IF NOT EXISTS chats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    match_id INTEGER UNIQUE REFERENCES matches(id) ON DELETE CASCADE,
                    user1_id INTEGER NOT NULL REFERENCES users(tg_id) ON DELETE CASCADE,
                    user2_id INTEGER NOT NULL REFERENCES users(tg_id) ON DELETE CASCADE,
                    status TEXT DEFAULT 'active',
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chat_id INTEGER NOT NULL REFERENCES chats(id) ON DELETE CASCADE,
                    sender_id INTEGER NOT NULL REFERENCES users(tg_id) ON DELETE CASCADE,
                    message_type TEXT DEFAULT 'text',
                    text TEXT,
                    file_id TEXT,
                    blocked_contact INTEGER DEFAULT 0,
                    original_message_id INTEGER,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    reporter_id INTEGER NOT NULL REFERENCES users(tg_id) ON DELETE CASCADE,
                    reported_id INTEGER NOT NULL REFERENCES users(tg_id) ON DELETE CASCADE,
                    chat_id INTEGER,
                    reason TEXT,
                    status TEXT DEFAULT 'open',
                    result TEXT,
                    created_at TEXT NOT NULL,
                    resolved_at TEXT,
                    resolved_by INTEGER
                );

                CREATE TABLE IF NOT EXISTS blocks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    blocker_id INTEGER NOT NULL REFERENCES users(tg_id) ON DELETE CASCADE,
                    blocked_id INTEGER NOT NULL REFERENCES users(tg_id) ON DELETE CASCADE,
                    created_at TEXT NOT NULL,
                    UNIQUE(blocker_id, blocked_id)
                );

                CREATE TABLE IF NOT EXISTS subscriptions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL REFERENCES users(tg_id) ON DELETE CASCADE,
                    plan TEXT,
                    starts_at TEXT NOT NULL,
                    ends_at TEXT NOT NULL,
                    source TEXT,
                    created_by INTEGER,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS vip_plans (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    days INTEGER NOT NULL,
                    price_toman INTEGER NOT NULL,
                    price_usdt REAL DEFAULT 0,
                    price_trx REAL DEFAULT 0,
                    description TEXT,
                    is_active INTEGER DEFAULT 1,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS contact_requests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    chat_id INTEGER NOT NULL REFERENCES chats(id) ON DELETE CASCADE,
                    from_user_id INTEGER NOT NULL REFERENCES users(tg_id) ON DELETE CASCADE,
                    to_user_id INTEGER NOT NULL REFERENCES users(tg_id) ON DELETE CASCADE,
                    contact_type TEXT NOT NULL,
                    contact_value TEXT NOT NULL,
                    status TEXT DEFAULT 'pending',
                    created_at TEXT NOT NULL,
                    responded_at TEXT
                );

                CREATE TABLE IF NOT EXISTS required_channels (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    chat_ref TEXT NOT NULL,
                    invite_link TEXT NOT NULL,
                    is_active INTEGER DEFAULT 1,
                    verified_count INTEGER DEFAULT 0,
                    created_by INTEGER,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS required_channel_joins (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    channel_id INTEGER NOT NULL REFERENCES required_channels(id) ON DELETE CASCADE,
                    user_id INTEGER NOT NULL REFERENCES users(tg_id) ON DELETE CASCADE,
                    verified_at TEXT NOT NULL,
                    UNIQUE(channel_id, user_id)
                );

                CREATE TABLE IF NOT EXISTS discount_codes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    code TEXT NOT NULL UNIQUE,
                    percent INTEGER NOT NULL,
                    assigned_user_id INTEGER REFERENCES users(tg_id) ON DELETE SET NULL,
                    status TEXT DEFAULT 'active',
                    reason TEXT,
                    created_by INTEGER,
                    created_at TEXT NOT NULL,
                    used_by INTEGER,
                    used_at TEXT
                );

                CREATE TABLE IF NOT EXISTS crm_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER REFERENCES users(tg_id) ON DELETE CASCADE,
                    event_type TEXT NOT NULL,
                    meta TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS marketing_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS automation_locks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL REFERENCES users(tg_id) ON DELETE CASCADE,
                    lock_key TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    UNIQUE(user_id, lock_key)
                );

                CREATE TABLE IF NOT EXISTS payment_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS payment_receipts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL REFERENCES users(tg_id) ON DELETE CASCADE,
                    plan_id INTEGER REFERENCES vip_plans(id) ON DELETE SET NULL,
                    payment_method TEXT,
                    discount_code TEXT,
                    status TEXT DEFAULT 'pending',
                    receipt_file_id TEXT,
                    note TEXT,
                    created_at TEXT NOT NULL,
                    reviewed_by INTEGER,
                    reviewed_at TEXT,
                    result_note TEXT
                );

                CREATE TABLE IF NOT EXISTS support_ticket_categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    is_active INTEGER DEFAULT 1,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS support_tickets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL REFERENCES users(tg_id) ON DELETE CASCADE,
                    category_id INTEGER REFERENCES support_ticket_categories(id) ON DELETE SET NULL,
                    status TEXT DEFAULT 'open',
                    subject TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    closed_at TEXT,
                    closed_by INTEGER
                );

                CREATE TABLE IF NOT EXISTS support_ticket_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ticket_id INTEGER NOT NULL REFERENCES support_tickets(id) ON DELETE CASCADE,
                    sender_id INTEGER NOT NULL,
                    sender_role TEXT NOT NULL,
                    message_type TEXT DEFAULT 'text',
                    text TEXT,
                    file_id TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS admin_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    admin_id INTEGER NOT NULL,
                    action TEXT NOT NULL,
                    target_user_id INTEGER,
                    meta TEXT,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS admin_permissions (
                    admin_id INTEGER NOT NULL REFERENCES users(tg_id) ON DELETE CASCADE,
                    permission TEXT NOT NULL,
                    is_allowed INTEGER DEFAULT 1,
                    granted_by INTEGER,
                    granted_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    PRIMARY KEY(admin_id, permission)
                );

                CREATE TABLE IF NOT EXISTS admin_chat_views (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    admin_id INTEGER NOT NULL,
                    chat_id INTEGER NOT NULL REFERENCES chats(id) ON DELETE CASCADE,
                    created_at TEXT NOT NULL
                );

                CREATE INDEX IF NOT EXISTS idx_profiles_status ON profiles(status);
                CREATE INDEX IF NOT EXISTS idx_profile_photo_requests_status ON profile_photo_requests(status, created_at);
                CREATE INDEX IF NOT EXISTS idx_messages_chat ON messages(chat_id, id);
                CREATE INDEX IF NOT EXISTS idx_chats_users ON chats(user1_id, user2_id);
                CREATE INDEX IF NOT EXISTS idx_reports_status ON reports(status);
                CREATE INDEX IF NOT EXISTS idx_likes_to_user ON likes(to_user_id, created_at);
                CREATE INDEX IF NOT EXISTS idx_required_channel_joins ON required_channel_joins(channel_id, user_id);
                CREATE INDEX IF NOT EXISTS idx_discount_assigned ON discount_codes(assigned_user_id, status);
                CREATE INDEX IF NOT EXISTS idx_crm_events_user ON crm_events(user_id, created_at);
                CREATE INDEX IF NOT EXISTS idx_support_tickets_status ON support_tickets(status, updated_at);
                CREATE INDEX IF NOT EXISTS idx_support_messages_ticket ON support_ticket_messages(ticket_id, id);
                CREATE INDEX IF NOT EXISTS idx_payment_receipts_status ON payment_receipts(status, created_at);
                CREATE INDEX IF NOT EXISTS idx_admin_permissions_admin ON admin_permissions(admin_id, is_allowed);
                """
            )

            # Lightweight migrations for databases created by older versions.
            self._add_column_if_missing(con, "reports", "result", "TEXT")
            self._add_column_if_missing(con, "reports", "resolved_at", "TEXT")
            self._add_column_if_missing(con, "reports", "resolved_by", "INTEGER")
            self._add_column_if_missing(con, "vip_plans", "price_usdt", "REAL DEFAULT 0")
            self._add_column_if_missing(con, "vip_plans", "price_trx", "REAL DEFAULT 0")
            self._add_column_if_missing(con, "payment_receipts", "discount_code", "TEXT")
            self._add_column_if_missing(con, "payment_receipts", "result_note", "TEXT")
            self._add_column_if_missing(con, "payment_receipts", "amount_toman", "INTEGER DEFAULT 0")
            self._add_column_if_missing(con, "payment_receipts", "amount_usdt", "REAL DEFAULT 0")
            self._add_column_if_missing(con, "payment_receipts", "amount_trx", "REAL DEFAULT 0")
            self._add_column_if_missing(con, "payment_receipts", "final_toman", "INTEGER DEFAULT 0")
            self._add_column_if_missing(con, "payment_receipts", "final_usdt", "REAL DEFAULT 0")
            self._add_column_if_missing(con, "payment_receipts", "final_trx", "REAL DEFAULT 0")
            self._add_column_if_missing(con, "payment_receipts", "discount_percent", "INTEGER DEFAULT 0")
            self._add_column_if_missing(con, "payment_receipts", "tx_hash", "TEXT")
            self._add_column_if_missing(con, "payment_receipts", "ticket_id", "INTEGER")
            self._add_column_if_missing(con, "support_tickets", "priority", "TEXT DEFAULT 'normal'")
            self._add_column_if_missing(con, "support_tickets", "assigned_admin_id", "INTEGER")
            self._add_column_if_missing(con, "support_tickets", "internal_note", "TEXT")
            self._add_column_if_missing(con, "required_channels", "campaign_code", "TEXT")
            self._add_column_if_missing(con, "required_channels", "click_count", "INTEGER DEFAULT 0")
            self._add_column_if_missing(con, "users", "rules_version", "TEXT")
            self._add_column_if_missing(con, "users", "rules_accepted_at", "TEXT")

            con.execute("CREATE INDEX IF NOT EXISTS idx_support_tickets_priority ON support_tickets(priority, updated_at)")
            con.execute("CREATE INDEX IF NOT EXISTS idx_payment_receipts_user ON payment_receipts(user_id, created_at)")

            default_payment = {
                "card_number": "6037-XXXX-XXXX-XXXX",
                "card_holder": "نام صاحب کارت",
                "usdt_trc20_wallet": "YOUR_USDT_TRC20_WALLET_ADDRESS",
                "trx_wallet": "YOUR_TRX_WALLET_ADDRESS",
                "payment_note": "بعد از پرداخت، عکس رسید یا هش تراکنش را داخل تیکت پشتیبانی ارسال کنید.",
                "card_enabled": "1",
                "usdt_trc20_enabled": "1",
                "trx_enabled": "1",
            }
            for key, value in default_payment.items():
                con.execute(
                    "INSERT INTO payment_settings(key, value, updated_at) VALUES(?,?,?) ON CONFLICT(key) DO NOTHING",
                    (key, value, now_iso()),
                )

            default_categories = ["پرداخت و VIP", "مشکل فنی", "گزارش کاربر", "حذف حساب", "سایر موارد"]
            for title in default_categories:
                con.execute(
                    "INSERT INTO support_ticket_categories(title, is_active, created_at) SELECT ?,1,? WHERE NOT EXISTS (SELECT 1 FROM support_ticket_categories WHERE title=?)",
                    (title, now_iso(), title),
                )

            default_marketing = {
                "inactive_days": "7",
                "inactive_discount_percent": "10",
                "like_reward_threshold": "20",
                "like_reward_percent": "10",
                "auto_like_reward_enabled": "1",
                "auto_inactive_enabled": "0",
                "vip_expiry_days": "3",
                "vip_expiry_discount_percent": "10",
                "chat_retention_days": "60",
            }
            for key, value in default_marketing.items():
                con.execute(
                    "INSERT INTO marketing_settings(key, value, updated_at) VALUES(?,?,?) ON CONFLICT(key) DO NOTHING",
                    (key, value, now_iso()),
                )

            existing_plans = con.execute("SELECT COUNT(*) AS c FROM vip_plans").fetchone()["c"]
            if not existing_plans:
                default_plans = [
                    ("VIP یک‌روزه", 1, 29000, 1.0, 10.0, "تست امکانات VIP برای ۲۴ ساعت"),
                    ("VIP هفتگی", 7, 129000, 3.0, 30.0, "اشتراک ویژه هفت‌روزه"),
                    ("VIP ماهانه", 30, 349000, 8.0, 80.0, "اشتراک ویژه سی‌روزه"),
                    ("بوست ۲۴ ساعته", 1, 49000, 1.5, 15.0, "نمایش بالاتر پروفایل برای ۲۴ ساعت"),
                ]
                for title, days, price, price_usdt, price_trx, description in default_plans:
                    con.execute(
                        "INSERT INTO vip_plans(title, days, price_toman, price_usdt, price_trx, description, is_active, created_at, updated_at) VALUES(?,?,?,?,?,?,1,?,?)",
                        (title, days, price, price_usdt, price_trx, description, now_iso(), now_iso()),
                    )

            for admin_id in admin_ids:
                con.execute(
                    "INSERT INTO users(tg_id, is_admin, created_at, last_active) VALUES(?,1,?,?) "
                    "ON CONFLICT(tg_id) DO UPDATE SET is_admin=1",
                    (admin_id, now_iso(), now_iso()),
                )

    def _add_column_if_missing(self, con: sqlite3.Connection, table: str, column: str, ddl: str) -> None:
        columns = {row["name"] for row in con.execute(f"PRAGMA table_info({table})").fetchall()}
        if column not in columns:
            con.execute(f"ALTER TABLE {table} ADD COLUMN {column} {ddl}")

    def upsert_user(self, tg_id: int, username: str | None, first_name: str | None) -> sqlite3.Row:
        with self.tx() as con:
            con.execute(
                "INSERT INTO users(tg_id, username, first_name, created_at, last_active) VALUES(?,?,?,?,?) "
                "ON CONFLICT(tg_id) DO UPDATE SET username=excluded.username, first_name=excluded.first_name, last_active=excluded.last_active",
                (tg_id, username, first_name, now_iso(), now_iso()),
            )
            return con.execute("SELECT * FROM users WHERE tg_id=?", (tg_id,)).fetchone()

    def get_user(self, tg_id: int) -> sqlite3.Row | None:
        with self.tx() as con:
            return con.execute("SELECT * FROM users WHERE tg_id=?", (tg_id,)).fetchone()

    def is_admin(self, tg_id: int) -> bool:
        row = self.get_user(tg_id)
        return bool(row and row["is_admin"])

    def add_admin(self, actor_id: int, target_id: int, permissions: Iterable[str] | None = None) -> None:
        with self.tx() as con:
            con.execute(
                "INSERT INTO users(tg_id, is_admin, created_at, last_active) VALUES(?,1,?,?) "
                "ON CONFLICT(tg_id) DO UPDATE SET is_admin=1",
                (target_id, now_iso(), now_iso()),
            )
            for perm in permissions or []:
                con.execute(
                    "INSERT INTO admin_permissions(admin_id, permission, is_allowed, granted_by, granted_at, updated_at) VALUES(?,?,?,?,?,?) "
                    "ON CONFLICT(admin_id, permission) DO UPDATE SET is_allowed=1, granted_by=excluded.granted_by, updated_at=excluded.updated_at",
                    (target_id, str(perm), 1, actor_id, now_iso(), now_iso()),
                )
            self._log_admin(con, actor_id, "add_admin", target_id, "permissions=" + ",".join([str(p) for p in (permissions or [])]))

    def remove_admin(self, actor_id: int, target_id: int) -> None:
        with self.tx() as con:
            con.execute("UPDATE users SET is_admin=0 WHERE tg_id=?", (target_id,))
            con.execute("DELETE FROM admin_permissions WHERE admin_id=?", (target_id,))
            self._log_admin(con, actor_id, "remove_admin", target_id, None)

    def set_admin_permission(self, actor_id: int, target_id: int, permission: str, allowed: bool) -> None:
        with self.tx() as con:
            con.execute(
                "INSERT INTO users(tg_id, is_admin, created_at, last_active) VALUES(?,1,?,?) "
                "ON CONFLICT(tg_id) DO UPDATE SET is_admin=1",
                (target_id, now_iso(), now_iso()),
            )
            con.execute(
                "INSERT INTO admin_permissions(admin_id, permission, is_allowed, granted_by, granted_at, updated_at) VALUES(?,?,?,?,?,?) "
                "ON CONFLICT(admin_id, permission) DO UPDATE SET is_allowed=excluded.is_allowed, granted_by=excluded.granted_by, updated_at=excluded.updated_at",
                (target_id, permission, 1 if allowed else 0, actor_id, now_iso(), now_iso()),
            )
            self._log_admin(con, actor_id, "set_admin_permission", target_id, f"{permission}={'1' if allowed else '0'}")

    def grant_all_admin_permissions(self, actor_id: int, target_id: int, permissions: Iterable[str]) -> None:
        with self.tx() as con:
            con.execute(
                "INSERT INTO users(tg_id, is_admin, created_at, last_active) VALUES(?,1,?,?) "
                "ON CONFLICT(tg_id) DO UPDATE SET is_admin=1",
                (target_id, now_iso(), now_iso()),
            )
            for permission in permissions:
                con.execute(
                    "INSERT INTO admin_permissions(admin_id, permission, is_allowed, granted_by, granted_at, updated_at) VALUES(?,?,?,?,?,?) "
                    "ON CONFLICT(admin_id, permission) DO UPDATE SET is_allowed=1, granted_by=excluded.granted_by, updated_at=excluded.updated_at",
                    (target_id, permission, 1, actor_id, now_iso(), now_iso()),
                )
            self._log_admin(con, actor_id, "grant_all_admin_permissions", target_id, ",".join([str(p) for p in permissions]))

    def revoke_all_admin_permissions(self, actor_id: int, target_id: int) -> None:
        with self.tx() as con:
            con.execute("UPDATE admin_permissions SET is_allowed=0, granted_by=?, updated_at=? WHERE admin_id=?", (actor_id, now_iso(), target_id))
            self._log_admin(con, actor_id, "revoke_all_admin_permissions", target_id, None)

    def admin_permissions(self, tg_id: int) -> set[str]:
        with self.tx() as con:
            return {str(r["permission"]) for r in con.execute("SELECT permission FROM admin_permissions WHERE admin_id=? AND is_allowed=1", (tg_id,)).fetchall()}

    def has_admin_permission(self, tg_id: int, permission: str) -> bool:
        with self.tx() as con:
            row = con.execute("SELECT 1 FROM admin_permissions WHERE admin_id=? AND permission=? AND is_allowed=1", (tg_id, permission)).fetchone()
            return bool(row)

    def admins_with_permission(self, permission: str) -> list[int]:
        with self.tx() as con:
            return [int(r["tg_id"]) for r in con.execute(
                """
                SELECT u.tg_id
                FROM users u
                JOIN admin_permissions p ON p.admin_id=u.tg_id
                WHERE u.is_admin=1 AND p.permission=? AND p.is_allowed=1
                """,
                (permission,),
            ).fetchall()]

    def list_admins(self, owner_ids: Iterable[int] | None = None) -> list[dict[str, Any]]:
        owners = {int(x) for x in (owner_ids or [])}
        with self.tx() as con:
            rows = con.execute(
                """
                SELECT u.tg_id, u.username, u.first_name, u.is_admin, u.created_at, u.last_active,
                       GROUP_CONCAT(CASE WHEN p.is_allowed=1 THEN p.permission END) AS permissions
                FROM users u
                LEFT JOIN admin_permissions p ON p.admin_id=u.tg_id
                WHERE u.is_admin=1 OR u.tg_id IN (%s)
                GROUP BY u.tg_id
                ORDER BY u.tg_id ASC
                """ % (",".join(["?"] * len(owners)) if owners else "NULL"),
                tuple(owners),
            ).fetchall()
            result: list[dict[str, Any]] = []
            for r in rows:
                result.append({
                    "tg_id": int(r["tg_id"]),
                    "username": r["username"],
                    "first_name": r["first_name"],
                    "is_admin": bool(r["is_admin"]),
                    "is_owner": int(r["tg_id"]) in owners,
                    "created_at": r["created_at"],
                    "last_active": r["last_active"],
                    "permissions": set((r["permissions"] or "").split(",")) if r["permissions"] else set(),
                })
            # Owners may not exist in users table if init has not run; add a safe placeholder.
            known = {a["tg_id"] for a in result}
            for oid in owners - known:
                result.append({"tg_id": oid, "username": None, "first_name": None, "is_admin": True, "is_owner": True, "created_at": None, "last_active": None, "permissions": set()})
            return result

    def get_admin_detail(self, target_id: int, owner_ids: Iterable[int] | None = None) -> dict[str, Any] | None:
        owners = {int(x) for x in (owner_ids or [])}
        row = self.get_user(target_id)
        if not row and target_id not in owners:
            return None
        perms = self.admin_permissions(target_id)
        return {
            "tg_id": target_id,
            "username": row["username"] if row else None,
            "first_name": row["first_name"] if row else None,
            "is_admin": bool(row["is_admin"]) if row else target_id in owners,
            "is_owner": target_id in owners,
            "permissions": perms,
            "created_at": row["created_at"] if row else None,
            "last_active": row["last_active"] if row else None,
        }

    def recent_admin_access_logs(self, limit: int = 20) -> list[sqlite3.Row]:
        with self.tx() as con:
            return con.execute(
                """
                SELECT * FROM admin_logs
                WHERE action IN ('add_admin','remove_admin','set_admin_permission','grant_all_admin_permissions','revoke_all_admin_permissions')
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

    def is_vip(self, tg_id: int) -> bool:
        row = self.get_user(tg_id)
        if not row or not row["vip_until"]:
            return False
        try:
            return datetime.fromisoformat(row["vip_until"]) > datetime.now(UTC)
        except ValueError:
            return False

    def set_vip(self, admin_id: int, user_id: int, days: int, plan_name: str | None = None) -> str:
        with self.tx() as con:
            user = con.execute("SELECT tg_id, vip_until FROM users WHERE tg_id=?", (user_id,)).fetchone()
            if not user:
                raise ValueError("این کاربر در دیتابیس وجود ندارد. اول باید /start زده باشد.")
            current_until = None
            if user["vip_until"]:
                try:
                    current_until = datetime.fromisoformat(user["vip_until"])
                except ValueError:
                    current_until = None
            base = max(current_until, datetime.now(UTC)) if current_until else datetime.now(UTC)
            until = (base + timedelta(days=days)).replace(microsecond=0).isoformat()
            plan_label = plan_name or f"manual_{days}_days"
            con.execute("UPDATE users SET vip_until=? WHERE tg_id=?", (until, user_id))
            con.execute(
                "INSERT INTO subscriptions(user_id, plan, starts_at, ends_at, source, created_by, created_at) VALUES(?,?,?,?,?,?,?)",
                (user_id, plan_label, now_iso(), until, "admin", admin_id, now_iso()),
            )
            self._log_admin(con, admin_id, "set_vip", user_id, f"plan={plan_label};days={days};until={until}")
            return until

    def remove_vip(self, admin_id: int, user_id: int) -> None:
        with self.tx() as con:
            con.execute("UPDATE users SET vip_until=NULL WHERE tg_id=?", (user_id,))
            self._log_admin(con, admin_id, "remove_vip", user_id, None)

    def get_vip_plans(self, active_only: bool = False) -> list[sqlite3.Row]:
        with self.tx() as con:
            where = "WHERE is_active=1" if active_only else ""
            return con.execute(f"SELECT * FROM vip_plans {where} ORDER BY days ASC, price_toman ASC, id ASC").fetchall()

    def get_vip_plan(self, plan_id: int) -> sqlite3.Row | None:
        with self.tx() as con:
            return con.execute("SELECT * FROM vip_plans WHERE id=?", (plan_id,)).fetchone()

    def create_vip_plan(self, admin_id: int, title: str, days: int, price_toman: int, description: str = "", price_usdt: float = 0.0, price_trx: float = 0.0) -> int:
        if not title or days <= 0 or price_toman < 0:
            raise ValueError("اطلاعات پلن معتبر نیست.")
        with self.tx() as con:
            cur = con.execute(
                "INSERT INTO vip_plans(title, days, price_toman, price_usdt, price_trx, description, is_active, created_at, updated_at) VALUES(?,?,?,?,?,?,1,?,?)",
                (title, days, price_toman, float(price_usdt or 0), float(price_trx or 0), description, now_iso(), now_iso()),
            )
            plan_id = int(cur.lastrowid)
            self._log_admin(con, admin_id, "create_vip_plan", None, f"plan_id={plan_id};title={title};days={days};price={price_toman}")
            return plan_id

    def update_vip_plan(self, admin_id: int, plan_id: int, field: str, value: Any) -> None:
        allowed = {"title", "days", "price_toman", "price_usdt", "price_trx", "description", "is_active"}
        if field not in allowed:
            raise ValueError("فیلد پلن معتبر نیست.")
        if field == "days":
            value = int(value)
            if value <= 0 or value > 3650:
                raise ValueError("مدت پلن معتبر نیست.")
        if field == "price_toman":
            value = int(value)
            if value < 0:
                raise ValueError("قیمت پلن معتبر نیست.")
        if field in {"price_usdt", "price_trx"}:
            value = float(value)
            if value < 0:
                raise ValueError("قیمت کریپتو معتبر نیست.")
        if field == "title" and (not str(value).strip() or len(str(value).strip()) > 60):
            raise ValueError("اسم پلن باید بین ۱ تا ۶۰ کاراکتر باشد.")
        with self.tx() as con:
            cur = con.execute(f"UPDATE vip_plans SET {field}=?, updated_at=? WHERE id=?", (value, now_iso(), plan_id))
            if cur.rowcount == 0:
                raise ValueError("پلن پیدا نشد.")
            self._log_admin(con, admin_id, "update_vip_plan", None, f"plan_id={plan_id};{field}={value}")

    def delete_vip_plan(self, admin_id: int, plan_id: int) -> None:
        with self.tx() as con:
            cur = con.execute("DELETE FROM vip_plans WHERE id=?", (plan_id,))
            if cur.rowcount == 0:
                raise ValueError("پلن پیدا نشد.")
            self._log_admin(con, admin_id, "delete_vip_plan", None, f"plan_id={plan_id}")

    def set_vip_by_plan(self, admin_id: int, user_id: int, plan_id: int) -> tuple[str, sqlite3.Row]:
        plan = self.get_vip_plan(plan_id)
        if not plan or not plan["is_active"]:
            raise ValueError("این پلن فعال نیست یا وجود ندارد.")
        until = self.set_vip(admin_id, user_id, int(plan["days"]), str(plan["title"]))
        return until, plan

    def ban_user(self, admin_id: int, user_id: int, banned: bool = True) -> None:
        with self.tx() as con:
            con.execute("UPDATE users SET is_banned=? WHERE tg_id=?", (1 if banned else 0, user_id))
            # Closing active chats makes bans effective immediately.
            if banned:
                con.execute("UPDATE chats SET status='closed' WHERE user1_id=? OR user2_id=?", (user_id, user_id))
            self._log_admin(con, admin_id, "ban_user" if banned else "unban_user", user_id, None)

    def delete_user_account(self, admin_or_user_id: int, user_id: int, by_admin: bool = False) -> None:
        with self.tx() as con:
            con.execute("DELETE FROM users WHERE tg_id=?", (user_id,))
            self._log_admin(con, admin_or_user_id, "admin_delete_account" if by_admin else "user_delete_account", user_id, None)

    def delete_profile(self, admin_id: int, user_id: int) -> None:
        with self.tx() as con:
            con.execute("DELETE FROM profiles WHERE user_id=?", (user_id,))
            self._log_admin(con, admin_id, "delete_profile", user_id, None)

    def ensure_profile(self, user_id: int) -> None:
        with self.tx() as con:
            con.execute(
                "INSERT INTO profiles(user_id, status, updated_at) VALUES(?, 'draft', ?) ON CONFLICT(user_id) DO NOTHING",
                (user_id, now_iso()),
            )
            con.execute(
                "INSERT INTO user_filters(user_id, updated_at) VALUES(?, ?) ON CONFLICT(user_id) DO NOTHING",
                (user_id, now_iso()),
            )

    def update_profile_field(self, user_id: int, field: str, value: Any) -> None:
        allowed = {"nickname", "age", "gender", "looking_for", "city", "goal", "interests", "bio", "photo_file_id", "status"}
        if field not in allowed:
            raise ValueError("Invalid profile field")
        with self.tx() as con:
            con.execute(f"UPDATE profiles SET {field}=?, updated_at=? WHERE user_id=?", (value, now_iso(), user_id))

    def create_profile_photo_request(self, user_id: int, file_id: str, request_type: str = "profile") -> int:
        with self.tx() as con:
            cur = con.execute(
                "INSERT INTO profile_photo_requests(user_id, file_id, request_type, status, created_at) VALUES(?,?,?,?,?)",
                (user_id, file_id, request_type, "pending", now_iso()),
            )
            request_id = int(cur.lastrowid)
            con.execute(
                "INSERT INTO crm_events(user_id, event_type, meta, created_at) VALUES(?,?,?,?)",
                (user_id, "profile_photo_submitted", f"request_id={request_id}", now_iso()),
            )
            return request_id

    def get_profile_photo_request(self, request_id: int) -> sqlite3.Row | None:
        with self.tx() as con:
            return con.execute(
                """
                SELECT r.*, p.nickname, p.age, p.gender, p.city, p.goal, p.interests, p.bio, p.status AS profile_status,
                       u.username, u.first_name, u.vip_until, u.trust_score
                FROM profile_photo_requests r
                JOIN users u ON u.tg_id=r.user_id
                LEFT JOIN profiles p ON p.user_id=r.user_id
                WHERE r.id=?
                """,
                (request_id,),
            ).fetchone()

    def get_pending_profile_photo_requests(self, limit: int = 20) -> list[sqlite3.Row]:
        with self.tx() as con:
            return con.execute(
                """
                SELECT r.*, p.nickname, p.age, p.gender, p.city, p.goal, p.interests, p.bio, p.status AS profile_status,
                       u.username, u.first_name, u.vip_until, u.trust_score
                FROM profile_photo_requests r
                JOIN users u ON u.tg_id=r.user_id
                LEFT JOIN profiles p ON p.user_id=r.user_id
                WHERE r.status='pending'
                ORDER BY r.created_at ASC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

    def review_profile_photo_request(self, admin_id: int, request_id: int, approved: bool, note: str | None = None) -> sqlite3.Row:
        with self.tx() as con:
            req = con.execute("SELECT * FROM profile_photo_requests WHERE id=?", (request_id,)).fetchone()
            if not req:
                raise ValueError("درخواست عکس پیدا نشد.")
            if req["status"] != "pending":
                raise ValueError("این درخواست قبلاً بررسی شده است.")
            new_status = "approved" if approved else "rejected"
            con.execute(
                "UPDATE profile_photo_requests SET status=?, reviewed_by=?, reviewed_at=?, result_note=? WHERE id=?",
                (new_status, admin_id, now_iso(), note, request_id),
            )
            if approved:
                con.execute("UPDATE profiles SET photo_file_id=?, updated_at=? WHERE user_id=?", (req["file_id"], now_iso(), req["user_id"]))
                con.execute("UPDATE users SET trust_score = MIN(100, trust_score + 5) WHERE tg_id=?", (req["user_id"],))
            else:
                con.execute("UPDATE users SET trust_score = MAX(0, trust_score - 2) WHERE tg_id=?", (req["user_id"],))
            self._log_admin(con, admin_id, "approve_profile_photo" if approved else "reject_profile_photo", int(req["user_id"]), f"request_id={request_id}")
            return req

    def complete_profile(self, user_id: int, approval_required: bool) -> str:
        status = "pending" if approval_required else "approved"
        self.update_profile_field(user_id, "status", status)
        with self.tx() as con:
            con.execute("UPDATE users SET trust_score = MIN(100, trust_score + 10) WHERE tg_id=?", (user_id,))
        return status

    def get_profile(self, user_id: int) -> sqlite3.Row | None:
        with self.tx() as con:
            return con.execute(
                "SELECT p.*, u.username, u.first_name, u.vip_until, u.trust_score, u.is_banned, u.last_active FROM profiles p JOIN users u ON p.user_id=u.tg_id WHERE p.user_id=?",
                (user_id,),
            ).fetchone()

    def get_pending_profiles(self, limit: int = 10) -> list[sqlite3.Row]:
        with self.tx() as con:
            return con.execute(
                "SELECT p.*, u.username, u.first_name, u.vip_until, u.trust_score FROM profiles p JOIN users u ON p.user_id=u.tg_id WHERE p.status='pending' ORDER BY p.updated_at ASC LIMIT ?",
                (limit,),
            ).fetchall()

    def approve_profile(self, admin_id: int, user_id: int, approved: bool) -> None:
        with self.tx() as con:
            con.execute("UPDATE profiles SET status=?, updated_at=? WHERE user_id=?", ("approved" if approved else "rejected", now_iso(), user_id))
            if approved:
                con.execute("UPDATE users SET trust_score = MIN(100, trust_score + 15) WHERE tg_id=?", (user_id,))
            else:
                con.execute("UPDATE users SET trust_score = MAX(0, trust_score - 10) WHERE tg_id=?", (user_id,))
            self._log_admin(con, admin_id, "approve_profile" if approved else "reject_profile", user_id, None)

    def get_user_filter(self, user_id: int) -> sqlite3.Row | None:
        with self.tx() as con:
            con.execute("INSERT INTO user_filters(user_id, updated_at) VALUES(?, ?) ON CONFLICT(user_id) DO NOTHING", (user_id, now_iso()))
            return con.execute("SELECT * FROM user_filters WHERE user_id=?", (user_id,)).fetchone()

    def update_user_filter(self, user_id: int, field: str, value: Any) -> None:
        allowed = {"gender", "city", "min_age", "max_age", "with_photo", "online_only"}
        if field not in allowed:
            raise ValueError("Invalid filter field")
        with self.tx() as con:
            con.execute("INSERT INTO user_filters(user_id, updated_at) VALUES(?, ?) ON CONFLICT(user_id) DO NOTHING", (user_id, now_iso()))
            con.execute(f"UPDATE user_filters SET {field}=?, updated_at=? WHERE user_id=?", (value, now_iso(), user_id))

    def reset_user_filter(self, user_id: int) -> None:
        with self.tx() as con:
            con.execute(
                "INSERT INTO user_filters(user_id, updated_at) VALUES(?, ?) ON CONFLICT(user_id) DO UPDATE SET gender='default', city=NULL, min_age=NULL, max_age=NULL, with_photo=0, online_only=0, updated_at=excluded.updated_at",
                (user_id, now_iso()),
            )

    def get_candidate(self, viewer_id: int, photo_only: bool = True) -> sqlite3.Row | None:
        viewer = self.get_profile(viewer_id)
        filters = self.get_user_filter(viewer_id)
        if not viewer:
            return None

        conditions = [
            "p.status='approved'",
            "u.is_banned=0",
            "p.user_id != ?",
            "p.user_id NOT IN (SELECT to_user_id FROM likes WHERE from_user_id=?)",
            "p.user_id NOT IN (SELECT to_user_id FROM skips WHERE from_user_id=?)",
            "p.user_id NOT IN (SELECT blocked_id FROM blocks WHERE blocker_id=?)",
            "p.user_id NOT IN (SELECT blocker_id FROM blocks WHERE blocked_id=?)",
        ]
        params: list[Any] = [viewer_id, viewer_id, viewer_id, viewer_id, viewer_id]

        gender_filter = (filters["gender"] if filters else "default") or "default"
        if gender_filter == "default":
            gender_filter = viewer["looking_for"] or "همه"
        if gender_filter != "همه":
            conditions.append("p.gender = ?")
            params.append(gender_filter)

        if photo_only:
            conditions.append("p.photo_file_id IS NOT NULL AND p.photo_file_id != ''")

        if filters:
            if filters["city"]:
                conditions.append("LOWER(p.city) = LOWER(?)")
                params.append(str(filters["city"]).strip())
            if filters["min_age"]:
                conditions.append("p.age >= ?")
                params.append(int(filters["min_age"]))
            if filters["max_age"]:
                conditions.append("p.age <= ?")
                params.append(int(filters["max_age"]))
            if filters["with_photo"]:
                conditions.append("p.photo_file_id IS NOT NULL AND p.photo_file_id != ''")
            if filters["online_only"]:
                conditions.append("datetime(u.last_active) >= datetime('now', '-20 minutes')")

        where_sql = " AND ".join(conditions)
        with self.tx() as con:
            return con.execute(
                f"""
                SELECT p.*, u.username, u.vip_until, u.trust_score, u.last_active
                FROM profiles p
                JOIN users u ON p.user_id = u.tg_id
                WHERE {where_sql}
                ORDER BY
                  RANDOM()
                LIMIT 1
                """,
                tuple(params),
            ).fetchone()

    def add_like(self, from_user_id: int, to_user_id: int) -> bool:
        with self.tx() as con:
            con.execute(
                "INSERT OR IGNORE INTO likes(from_user_id, to_user_id, created_at) VALUES(?,?,?)",
                (from_user_id, to_user_id, now_iso()),
            )
            con.execute("UPDATE users SET trust_score = MIN(100, trust_score + 1) WHERE tg_id=?", (from_user_id,))
            reverse = con.execute(
                "SELECT 1 FROM likes WHERE from_user_id=? AND to_user_id=?",
                (to_user_id, from_user_id),
            ).fetchone()
            return bool(reverse)

    def add_skip(self, from_user_id: int, to_user_id: int) -> None:
        with self.tx() as con:
            con.execute(
                "INSERT OR IGNORE INTO skips(from_user_id, to_user_id, created_at) VALUES(?,?,?)",
                (from_user_id, to_user_id, now_iso()),
            )

    def incoming_likes(self, user_id: int, limit: int = 20) -> list[sqlite3.Row]:
        with self.tx() as con:
            return con.execute(
                """
                SELECT p.*, u.username, u.vip_until, u.trust_score, l.created_at AS liked_at
                FROM likes l
                JOIN profiles p ON p.user_id=l.from_user_id
                JOIN users u ON u.tg_id=l.from_user_id
                WHERE l.to_user_id=?
                  AND p.status='approved'
                  AND u.is_banned=0
                  AND l.from_user_id NOT IN (SELECT to_user_id FROM likes WHERE from_user_id=?)
                  AND l.from_user_id NOT IN (SELECT blocked_id FROM blocks WHERE blocker_id=?)
                ORDER BY l.id DESC LIMIT ?
                """,
                (user_id, user_id, user_id, limit),
            ).fetchall()

    def create_match_and_chat(self, user_a: int, user_b: int) -> tuple[int, int]:
        u1, u2 = sorted((user_a, user_b))
        with self.tx() as con:
            con.execute(
                "INSERT OR IGNORE INTO matches(user1_id, user2_id, status, created_at) VALUES(?,?, 'active', ?)",
                (u1, u2, now_iso()),
            )
            match = con.execute("SELECT id FROM matches WHERE user1_id=? AND user2_id=?", (u1, u2)).fetchone()
            con.execute(
                "INSERT OR IGNORE INTO chats(match_id, user1_id, user2_id, status, created_at) VALUES(?,?,?, 'active', ?)",
                (match["id"], u1, u2, now_iso()),
            )
            chat = con.execute("SELECT id FROM chats WHERE match_id=?", (match["id"],)).fetchone()
            return match["id"], chat["id"]

    def get_chat(self, chat_id: int) -> sqlite3.Row | None:
        with self.tx() as con:
            return con.execute("SELECT * FROM chats WHERE id=?", (chat_id,)).fetchone()

    def get_user_chats(self, user_id: int, active_only: bool = True) -> list[sqlite3.Row]:
        status_sql = "AND c.status='active'" if active_only else ""
        with self.tx() as con:
            return con.execute(
                f"""
                SELECT c.*, 
                       CASE WHEN c.user1_id=? THEN c.user2_id ELSE c.user1_id END AS peer_id,
                       p.nickname AS peer_nickname
                FROM chats c
                LEFT JOIN profiles p ON p.user_id = CASE WHEN c.user1_id=? THEN c.user2_id ELSE c.user1_id END
                WHERE (c.user1_id=? OR c.user2_id=?) {status_sql}
                ORDER BY c.id DESC
                """,
                (user_id, user_id, user_id, user_id),
            ).fetchall()

    def get_peer_id(self, chat_id: int, user_id: int) -> int | None:
        chat = self.get_chat(chat_id)
        if not chat or chat["status"] != "active":
            return None
        if chat["user1_id"] == user_id:
            return chat["user2_id"]
        if chat["user2_id"] == user_id:
            return chat["user1_id"]
        return None

    def close_chat(self, chat_id: int) -> None:
        with self.tx() as con:
            con.execute("UPDATE chats SET status='closed' WHERE id=?", (chat_id,))

    def add_message(self, chat_id: int, sender_id: int, text: str | None, message_type: str = "text", file_id: str | None = None, blocked_contact: bool = False, original_message_id: int | None = None) -> int:
        with self.tx() as con:
            cur = con.execute(
                "INSERT INTO messages(chat_id, sender_id, message_type, text, file_id, blocked_contact, original_message_id, created_at) VALUES(?,?,?,?,?,?,?,?)",
                (chat_id, sender_id, message_type, text, file_id, 1 if blocked_contact else 0, original_message_id, now_iso()),
            )
            return int(cur.lastrowid)

    def get_recent_chats(self, limit: int = 20) -> list[sqlite3.Row]:
        with self.tx() as con:
            return con.execute(
                """
                SELECT c.*, p1.nickname AS user1_name, p2.nickname AS user2_name,
                       (SELECT COUNT(*) FROM messages m WHERE m.chat_id=c.id) AS message_count
                FROM chats c
                LEFT JOIN profiles p1 ON p1.user_id=c.user1_id
                LEFT JOIN profiles p2 ON p2.user_id=c.user2_id
                ORDER BY c.id DESC LIMIT ?
                """,
                (limit,),
            ).fetchall()

    def get_chat_messages(self, chat_id: int, limit: int = 50) -> list[sqlite3.Row]:
        with self.tx() as con:
            return con.execute(
                """
                SELECT m.*, p.nickname AS sender_name
                FROM messages m
                LEFT JOIN profiles p ON p.user_id=m.sender_id
                WHERE m.chat_id=?
                ORDER BY m.id DESC LIMIT ?
                """,
                (chat_id, limit),
            ).fetchall()[::-1]

    def log_admin_chat_view(self, admin_id: int, chat_id: int) -> None:
        with self.tx() as con:
            con.execute("INSERT INTO admin_chat_views(admin_id, chat_id, created_at) VALUES(?,?,?)", (admin_id, chat_id, now_iso()))
            self._log_admin(con, admin_id, "view_chat", None, f"chat_id={chat_id}")

    def get_admin_chat_views(self, chat_id: int, limit: int = 10) -> list[sqlite3.Row]:
        with self.tx() as con:
            return con.execute("SELECT * FROM admin_chat_views WHERE chat_id=? ORDER BY id DESC LIMIT ?", (chat_id, limit)).fetchall()

    def add_report(self, reporter_id: int, reported_id: int, chat_id: int | None, reason: str = "گزارش سریع") -> int:
        with self.tx() as con:
            cur = con.execute(
                "INSERT INTO reports(reporter_id, reported_id, chat_id, reason, status, created_at) VALUES(?,?,?,?, 'open', ?)",
                (reporter_id, reported_id, chat_id, reason, now_iso()),
            )
            con.execute("UPDATE users SET trust_score = MAX(0, trust_score - 10) WHERE tg_id=?", (reported_id,))
            open_reports = con.execute("SELECT COUNT(*) AS c FROM reports WHERE reported_id=? AND status='open'", (reported_id,)).fetchone()["c"]
            if open_reports >= 5:
                con.execute("UPDATE users SET is_banned=1 WHERE tg_id=?", (reported_id,))
                con.execute("UPDATE chats SET status='closed' WHERE user1_id=? OR user2_id=?", (reported_id, reported_id))
            return int(cur.lastrowid)

    def add_block(self, blocker_id: int, blocked_id: int) -> None:
        with self.tx() as con:
            con.execute(
                "INSERT OR IGNORE INTO blocks(blocker_id, blocked_id, created_at) VALUES(?,?,?)",
                (blocker_id, blocked_id, now_iso()),
            )
            con.execute("UPDATE users SET trust_score = MAX(0, trust_score - 5) WHERE tg_id=?", (blocked_id,))
            con.execute(
                "UPDATE chats SET status='closed' WHERE (user1_id=? AND user2_id=?) OR (user1_id=? AND user2_id=?)",
                (blocker_id, blocked_id, blocked_id, blocker_id),
            )

    def unblock(self, blocker_id: int, blocked_id: int) -> None:
        with self.tx() as con:
            con.execute("DELETE FROM blocks WHERE blocker_id=? AND blocked_id=?", (blocker_id, blocked_id))

    def get_blocks(self, blocker_id: int) -> list[sqlite3.Row]:
        with self.tx() as con:
            return con.execute(
                """
                SELECT b.*, p.nickname AS blocked_name
                FROM blocks b
                LEFT JOIN profiles p ON p.user_id=b.blocked_id
                WHERE b.blocker_id=?
                ORDER BY b.id DESC
                """,
                (blocker_id,),
            ).fetchall()

    def get_open_reports(self, limit: int = 20) -> list[sqlite3.Row]:
        with self.tx() as con:
            return con.execute(
                "SELECT r.*, pr.nickname AS reporter_name, pd.nickname AS reported_name FROM reports r "
                "LEFT JOIN profiles pr ON pr.user_id=r.reporter_id "
                "LEFT JOIN profiles pd ON pd.user_id=r.reported_id "
                "WHERE r.status='open' ORDER BY r.id DESC LIMIT ?",
                (limit,),
            ).fetchall()

    def get_report(self, report_id: int) -> sqlite3.Row | None:
        with self.tx() as con:
            return con.execute(
                "SELECT r.*, pr.nickname AS reporter_name, pd.nickname AS reported_name FROM reports r "
                "LEFT JOIN profiles pr ON pr.user_id=r.reporter_id "
                "LEFT JOIN profiles pd ON pd.user_id=r.reported_id "
                "WHERE r.id=?",
                (report_id,),
            ).fetchone()

    def resolve_report(self, admin_id: int, report_id: int, status: str, result: str = "") -> None:
        if status not in {"resolved", "ignored"}:
            raise ValueError("Invalid report status")
        with self.tx() as con:
            report = con.execute("SELECT * FROM reports WHERE id=?", (report_id,)).fetchone()
            if not report:
                raise ValueError("گزارش پیدا نشد.")
            con.execute(
                "UPDATE reports SET status=?, result=?, resolved_at=?, resolved_by=? WHERE id=?",
                (status, result, now_iso(), admin_id, report_id),
            )
            self._log_admin(con, admin_id, f"report_{status}", report["reported_id"], f"report_id={report_id};result={result}")

    def create_contact_request(self, chat_id: int, from_user_id: int, to_user_id: int, contact_type: str, contact_value: str) -> int:
        with self.tx() as con:
            cur = con.execute(
                "INSERT INTO contact_requests(chat_id, from_user_id, to_user_id, contact_type, contact_value, status, created_at) VALUES(?,?,?,?,?, 'pending', ?)",
                (chat_id, from_user_id, to_user_id, contact_type, contact_value, now_iso()),
            )
            return int(cur.lastrowid)

    def get_contact_request(self, request_id: int) -> sqlite3.Row | None:
        with self.tx() as con:
            return con.execute("SELECT * FROM contact_requests WHERE id=?", (request_id,)).fetchone()

    def respond_contact_request(self, request_id: int, status: str) -> None:
        with self.tx() as con:
            con.execute("UPDATE contact_requests SET status=?, responded_at=? WHERE id=?", (status, now_iso(), request_id))

    def count_today(self, table: str, user_col: str, user_id: int) -> int:
        allowed = {"likes": "from_user_id", "messages": "sender_id"}
        if table not in allowed or allowed[table] != user_col:
            raise ValueError("Invalid count request")
        with self.tx() as con:
            return int(con.execute(
                f"SELECT COUNT(*) AS c FROM {table} WHERE {user_col}=? AND date(created_at)=date('now')",
                (user_id,),
            ).fetchone()["c"])

    def get_user_overview(self, user_id: int) -> dict[str, Any] | None:
        with self.tx() as con:
            user = con.execute("SELECT * FROM users WHERE tg_id=?", (user_id,)).fetchone()
            if not user:
                return None
            profile = con.execute("SELECT * FROM profiles WHERE user_id=?", (user_id,)).fetchone()
            stats = {
                "likes_sent": con.execute("SELECT COUNT(*) FROM likes WHERE from_user_id=?", (user_id,)).fetchone()[0],
                "likes_received": con.execute("SELECT COUNT(*) FROM likes WHERE to_user_id=?", (user_id,)).fetchone()[0],
                "reports_received": con.execute("SELECT COUNT(*) FROM reports WHERE reported_id=?", (user_id,)).fetchone()[0],
                "blocks_received": con.execute("SELECT COUNT(*) FROM blocks WHERE blocked_id=?", (user_id,)).fetchone()[0],
                "messages": con.execute("SELECT COUNT(*) FROM messages WHERE sender_id=?", (user_id,)).fetchone()[0],
                "chats": con.execute("SELECT COUNT(*) FROM chats WHERE user1_id=? OR user2_id=?", (user_id, user_id)).fetchone()[0],
            }
            return {"user": user, "profile": profile, "stats": stats}

    def adjust_trust(self, admin_id: int, user_id: int, delta: int) -> int:
        with self.tx() as con:
            con.execute("UPDATE users SET trust_score = MAX(0, MIN(100, trust_score + ?)) WHERE tg_id=?", (delta, user_id))
            score = con.execute("SELECT trust_score FROM users WHERE tg_id=?", (user_id,)).fetchone()["trust_score"]
            self._log_admin(con, admin_id, "adjust_trust", user_id, f"delta={delta};score={score}")
            return int(score)

    # ---------------- Required join channels ----------------
    def add_required_channel(self, admin_id: int, title: str, chat_ref: str, invite_link: str) -> int:
        if not title.strip() or not chat_ref.strip() or not invite_link.strip():
            raise ValueError("عنوان، شناسه کانال و لینک عضویت الزامی است.")
        with self.tx() as con:
            cur = con.execute(
                "INSERT INTO required_channels(title, chat_ref, invite_link, is_active, verified_count, created_by, created_at, updated_at) VALUES(?,?,?,?,?,?,?,?)",
                (title.strip(), chat_ref.strip(), invite_link.strip(), 1, 0, admin_id, now_iso(), now_iso()),
            )
            channel_id = int(cur.lastrowid)
            self._log_admin(con, admin_id, "add_required_channel", None, f"channel_id={channel_id};chat_ref={chat_ref};link={invite_link}")
            return channel_id

    def get_required_channels(self, active_only: bool = False) -> list[sqlite3.Row]:
        with self.tx() as con:
            where = "WHERE is_active=1" if active_only else ""
            return con.execute(f"SELECT * FROM required_channels {where} ORDER BY id DESC").fetchall()

    def get_required_channel(self, channel_id: int) -> sqlite3.Row | None:
        with self.tx() as con:
            return con.execute("SELECT * FROM required_channels WHERE id=?", (channel_id,)).fetchone()

    def toggle_required_channel(self, admin_id: int, channel_id: int) -> None:
        with self.tx() as con:
            row = con.execute("SELECT is_active FROM required_channels WHERE id=?", (channel_id,)).fetchone()
            if not row:
                raise ValueError("کانال پیدا نشد.")
            new_value = 0 if row["is_active"] else 1
            con.execute("UPDATE required_channels SET is_active=?, updated_at=? WHERE id=?", (new_value, now_iso(), channel_id))
            self._log_admin(con, admin_id, "toggle_required_channel", None, f"channel_id={channel_id};is_active={new_value}")

    def delete_required_channel(self, admin_id: int, channel_id: int) -> None:
        with self.tx() as con:
            con.execute("DELETE FROM required_channels WHERE id=?", (channel_id,))
            self._log_admin(con, admin_id, "delete_required_channel", None, f"channel_id={channel_id}")

    def mark_required_channel_join(self, channel_id: int, user_id: int) -> bool:
        with self.tx() as con:
            try:
                con.execute(
                    "INSERT INTO required_channel_joins(channel_id, user_id, verified_at) VALUES(?,?,?)",
                    (channel_id, user_id, now_iso()),
                )
                con.execute("UPDATE required_channels SET verified_count=verified_count+1, updated_at=? WHERE id=?", (now_iso(), channel_id))
                return True
            except sqlite3.IntegrityError:
                return False

    def user_joined_required_channels(self, user_id: int) -> set[int]:
        with self.tx() as con:
            return {int(r["channel_id"]) for r in con.execute("SELECT channel_id FROM required_channel_joins WHERE user_id=?", (user_id,)).fetchall()}

    # ---------------- Discounts and CRM ----------------
    def get_marketing_setting(self, key: str, default: str = "") -> str:
        with self.tx() as con:
            row = con.execute("SELECT value FROM marketing_settings WHERE key=?", (key,)).fetchone()
            return str(row["value"]) if row else default

    def set_marketing_setting(self, admin_id: int, key: str, value: str) -> None:
        allowed = {
            "inactive_days", "inactive_discount_percent",
            "like_reward_threshold", "like_reward_percent", "auto_like_reward_enabled",
            "auto_inactive_enabled", "vip_expiry_days", "vip_expiry_discount_percent",
            "chat_retention_days",
        }
        if key not in allowed:
            raise ValueError("تنظیمات معتبر نیست.")
        with self.tx() as con:
            con.execute(
                "INSERT INTO marketing_settings(key, value, updated_at) VALUES(?,?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at",
                (key, str(value), now_iso()),
            )
            self._log_admin(con, admin_id, "set_marketing_setting", None, f"{key}={value}")

    def marketing_settings(self) -> dict[str, str]:
        with self.tx() as con:
            rows = con.execute("SELECT key, value FROM marketing_settings").fetchall()
            return {str(r["key"]): str(r["value"]) for r in rows}

    def create_discount_code(self, admin_id: int, percent: int, assigned_user_id: int | None = None, reason: str = "manual") -> sqlite3.Row:
        if percent not in {5, 10, 20}:
            raise ValueError("درصد تخفیف فقط ۵، ۱۰ یا ۲۰ است.")
        import secrets, string
        alphabet = string.ascii_uppercase + string.digits
        with self.tx() as con:
            for _ in range(20):
                code = "VIP" + "".join(secrets.choice(alphabet) for _ in range(8))
                try:
                    cur = con.execute(
                        "INSERT INTO discount_codes(code, percent, assigned_user_id, status, reason, created_by, created_at) VALUES(?,?,?,?,?,?,?)",
                        (code, percent, assigned_user_id, "active", reason, admin_id, now_iso()),
                    )
                    self._log_admin(con, admin_id, "create_discount_code", assigned_user_id, f"code={code};percent={percent};reason={reason}")
                    return con.execute("SELECT * FROM discount_codes WHERE id=?", (int(cur.lastrowid),)).fetchone()
                except sqlite3.IntegrityError:
                    continue
        raise RuntimeError("ساخت کد تخفیف ناموفق بود.")

    def get_discount_codes(self, limit: int = 30) -> list[sqlite3.Row]:
        with self.tx() as con:
            return con.execute("SELECT * FROM discount_codes ORDER BY id DESC LIMIT ?", (limit,)).fetchall()

    def record_crm_event(self, user_id: int | None, event_type: str, meta: str | None = None) -> None:
        with self.tx() as con:
            con.execute("INSERT INTO crm_events(user_id, event_type, meta, created_at) VALUES(?,?,?,?)", (user_id, event_type, meta, now_iso()))

    def crm_dashboard(self) -> dict[str, int]:
        inactive_days = int(self.get_marketing_setting("inactive_days", "7"))
        with self.tx() as con:
            def one(q: str, args=()) -> int:
                return int(con.execute(q, args).fetchone()[0])
            return {
                "total_users": one("SELECT COUNT(*) FROM users"),
                "new_today": one("SELECT COUNT(*) FROM users WHERE date(created_at)=date('now')"),
                "active_24h": one("SELECT COUNT(*) FROM users WHERE datetime(last_active) >= datetime('now','-1 day')"),
                "inactive": one("SELECT COUNT(*) FROM users WHERE is_banned=0 AND (last_active IS NULL OR datetime(last_active) < datetime('now', ?))", (f"-{inactive_days} days",)),
                "vip_users": one("SELECT COUNT(*) FROM users WHERE vip_until IS NOT NULL AND datetime(vip_until)>datetime('now')"),
                "discount_active": one("SELECT COUNT(*) FROM discount_codes WHERE status='active'"),
                "discount_total": one("SELECT COUNT(*) FROM discount_codes"),
                "join_channels": one("SELECT COUNT(*) FROM required_channels"),
                "join_verified": one("SELECT COUNT(*) FROM required_channel_joins"),
            }

    def inactive_users(self, days: int, limit: int = 50) -> list[sqlite3.Row]:
        with self.tx() as con:
            return con.execute(
                "SELECT u.*, p.nickname FROM users u LEFT JOIN profiles p ON p.user_id=u.tg_id WHERE u.is_banned=0 AND (u.last_active IS NULL OR datetime(u.last_active) < datetime('now', ?)) ORDER BY u.last_active ASC LIMIT ?",
                (f"-{days} days", limit),
            ).fetchall()

    def random_users(self, limit: int, exclude_vip: bool = False) -> list[sqlite3.Row]:
        where = "WHERE is_banned=0"
        if exclude_vip:
            where += " AND (vip_until IS NULL OR datetime(vip_until)<=datetime('now'))"
        with self.tx() as con:
            return con.execute(f"SELECT * FROM users {where} ORDER BY RANDOM() LIMIT ?", (limit,)).fetchall()

    def recent_users(self, limit: int = 20) -> list[sqlite3.Row]:
        with self.tx() as con:
            return con.execute("SELECT u.*, p.nickname, p.status FROM users u LEFT JOIN profiles p ON p.user_id=u.tg_id ORDER BY u.created_at DESC LIMIT ?", (limit,)).fetchall()

    def top_liked_users(self, limit: int = 20) -> list[sqlite3.Row]:
        with self.tx() as con:
            return con.execute(
                "SELECT u.tg_id, u.username, u.first_name, p.nickname, COUNT(l.id) AS likes_received FROM users u LEFT JOIN profiles p ON p.user_id=u.tg_id LEFT JOIN likes l ON l.to_user_id=u.tg_id GROUP BY u.tg_id ORDER BY likes_received DESC, u.created_at DESC LIMIT ?",
                (limit,),
            ).fetchall()

    def likes_received_count(self, user_id: int) -> int:
        with self.tx() as con:
            return int(con.execute("SELECT COUNT(*) FROM likes WHERE to_user_id=?", (user_id,)).fetchone()[0])

    def acquire_automation_lock(self, user_id: int, lock_key: str) -> bool:
        with self.tx() as con:
            try:
                con.execute("INSERT INTO automation_locks(user_id, lock_key, created_at) VALUES(?,?,?)", (user_id, lock_key, now_iso()))
                return True
            except sqlite3.IntegrityError:
                return False

    # ---------------- Payments ----------------
    def get_payment_settings(self) -> dict[str, str]:
        with self.tx() as con:
            rows = con.execute("SELECT key, value FROM payment_settings").fetchall()
            return {str(r["key"]): str(r["value"]) for r in rows}

    def set_payment_setting(self, admin_id: int, key: str, value: str) -> None:
        allowed = {
            "card_number", "card_holder", "usdt_trc20_wallet", "trx_wallet", "payment_note",
            "card_enabled", "usdt_trc20_enabled", "trx_enabled",
        }
        if key not in allowed:
            raise ValueError("تنظیمات پرداخت معتبر نیست.")
        clean_value = str(value).strip()
        if key.endswith("_enabled"):
            clean_value = "1" if clean_value in {"1", "true", "True", "on", "روشن", "فعال"} else "0"
        elif not clean_value:
            raise ValueError("مقدار نمی‌تواند خالی باشد.")
        with self.tx() as con:
            con.execute(
                "INSERT INTO payment_settings(key, value, updated_at) VALUES(?,?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value, updated_at=excluded.updated_at",
                (key, clean_value, now_iso()),
            )
            self._log_admin(con, admin_id, "set_payment_setting", None, f"{key}=updated")

    def payment_method_enabled(self, method: str) -> bool:
        mapping = {"card": "card_enabled", "usdt_trc20": "usdt_trc20_enabled", "trx": "trx_enabled"}
        key = mapping.get(method)
        if not key:
            return False
        settings = self.get_payment_settings()
        return settings.get(key, "1") == "1"

    def toggle_payment_method(self, admin_id: int, method: str) -> bool:
        mapping = {"card": "card_enabled", "usdt_trc20": "usdt_trc20_enabled", "trx": "trx_enabled"}
        key = mapping.get(method)
        if not key:
            raise ValueError("روش پرداخت معتبر نیست.")
        current = self.get_payment_settings().get(key, "1") == "1"
        new_value = "0" if current else "1"
        self.set_payment_setting(admin_id, key, new_value)
        return new_value == "1"

    def get_discount_code(self, code: str, user_id: int | None = None) -> sqlite3.Row | None:
        clean = str(code or "").strip().upper()
        if not clean:
            return None
        with self.tx() as con:
            if user_id is None:
                return con.execute("SELECT * FROM discount_codes WHERE code=?", (clean,)).fetchone()
            return con.execute(
                "SELECT * FROM discount_codes WHERE code=? AND status='active' AND (assigned_user_id IS NULL OR assigned_user_id=?)",
                (clean, user_id),
            ).fetchone()

    def mark_discount_used(self, code: str, user_id: int) -> None:
        clean = str(code or "").strip().upper()
        if not clean:
            return
        with self.tx() as con:
            row = con.execute("SELECT * FROM discount_codes WHERE code=? AND status IN ('active','reserved')", (clean,)).fetchone()
            if not row:
                return
            con.execute("UPDATE discount_codes SET status='used', used_by=?, used_at=? WHERE code=?", (user_id, now_iso(), clean))

    def create_payment_receipt(
        self,
        user_id: int,
        plan_id: int | None,
        payment_method: str,
        receipt_file_id: str | None,
        note: str | None,
        discount_code: str | None = None,
        amount_toman: int = 0,
        amount_usdt: float = 0.0,
        amount_trx: float = 0.0,
        final_toman: int = 0,
        final_usdt: float = 0.0,
        final_trx: float = 0.0,
        discount_percent: int = 0,
        tx_hash: str | None = None,
        ticket_id: int | None = None,
    ) -> int:
        if payment_method not in {"card", "usdt_trc20", "trx", "other"}:
            raise ValueError("روش پرداخت معتبر نیست.")
        with self.tx() as con:
            cur = con.execute(
                """
                INSERT INTO payment_receipts(
                    user_id, plan_id, payment_method, discount_code, status, receipt_file_id, note, created_at,
                    amount_toman, amount_usdt, amount_trx, final_toman, final_usdt, final_trx,
                    discount_percent, tx_hash, ticket_id
                ) VALUES(?,?,?,?, 'pending', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id, plan_id, payment_method, str(discount_code or "").upper() or None, receipt_file_id, note, now_iso(),
                    int(amount_toman or 0), float(amount_usdt or 0), float(amount_trx or 0),
                    int(final_toman or 0), float(final_usdt or 0), float(final_trx or 0),
                    int(discount_percent or 0), tx_hash, ticket_id,
                ),
            )
            receipt_id = int(cur.lastrowid)
            if discount_code:
                clean_code = str(discount_code).strip().upper()
                row = con.execute(
                    "SELECT * FROM discount_codes WHERE code=? AND status='active' AND (assigned_user_id IS NULL OR assigned_user_id=?)",
                    (clean_code, user_id),
                ).fetchone()
                if row:
                    # Reserve the discount while the receipt is pending. It becomes used only after admin approval.
                    con.execute("UPDATE discount_codes SET status='reserved', used_by=?, used_at=NULL WHERE code=?", (user_id, clean_code))
            return receipt_id

    def get_pending_payment_receipts(self, limit: int = 30) -> list[sqlite3.Row]:
        with self.tx() as con:
            return con.execute(
                "SELECT pr.*, vp.title AS plan_title, vp.days, vp.price_toman, vp.price_usdt, vp.price_trx, p.nickname FROM payment_receipts pr LEFT JOIN vip_plans vp ON vp.id=pr.plan_id LEFT JOIN profiles p ON p.user_id=pr.user_id WHERE pr.status='pending' ORDER BY pr.id DESC LIMIT ?",
                (limit,),
            ).fetchall()

    def get_payment_receipt(self, receipt_id: int) -> sqlite3.Row | None:
        with self.tx() as con:
            return con.execute(
                "SELECT pr.*, vp.title AS plan_title, vp.days, vp.price_toman, vp.price_usdt, vp.price_trx, p.nickname FROM payment_receipts pr LEFT JOIN vip_plans vp ON vp.id=pr.plan_id LEFT JOIN profiles p ON p.user_id=pr.user_id WHERE pr.id=?",
                (receipt_id,),
            ).fetchone()

    def review_payment_receipt(self, admin_id: int, receipt_id: int, status: str, result_note: str = "") -> None:
        if status not in {"approved", "rejected"}:
            raise ValueError("وضعیت رسید معتبر نیست.")
        with self.tx() as con:
            row = con.execute("SELECT * FROM payment_receipts WHERE id=?", (receipt_id,)).fetchone()
            if not row:
                raise ValueError("رسید پیدا نشد.")
            con.execute("UPDATE payment_receipts SET status=?, reviewed_by=?, reviewed_at=?, result_note=? WHERE id=?", (status, admin_id, now_iso(), result_note, receipt_id))
            if row["discount_code"]:
                clean_code = str(row["discount_code"]).strip().upper()
                if status == "approved":
                    con.execute(
                        "UPDATE discount_codes SET status='used', used_by=?, used_at=? WHERE code=? AND status IN ('active','reserved')",
                        (row["user_id"], now_iso(), clean_code),
                    )
                elif status == "rejected":
                    con.execute(
                        "UPDATE discount_codes SET status='active', used_by=NULL, used_at=NULL WHERE code=? AND status='reserved' AND used_by=?",
                        (clean_code, row["user_id"]),
                    )
            self._log_admin(con, admin_id, f"payment_{status}", row["user_id"], f"receipt_id={receipt_id}")

    # ---------------- Support tickets ----------------
    def get_ticket_categories(self, active_only: bool = True) -> list[sqlite3.Row]:
        with self.tx() as con:
            where = "WHERE is_active=1" if active_only else ""
            return con.execute(f"SELECT * FROM support_ticket_categories {where} ORDER BY id ASC").fetchall()

    def add_ticket_category(self, admin_id: int, title: str) -> int:
        title = str(title).strip()
        if len(title) < 2 or len(title) > 50:
            raise ValueError("عنوان دسته باید بین ۲ تا ۵۰ کاراکتر باشد.")
        with self.tx() as con:
            cur = con.execute("INSERT INTO support_ticket_categories(title, is_active, created_at) VALUES(?,1,?)", (title, now_iso()))
            category_id = int(cur.lastrowid)
            self._log_admin(con, admin_id, "add_ticket_category", None, f"category_id={category_id};title={title}")
            return category_id

    def toggle_ticket_category(self, admin_id: int, category_id: int) -> None:
        with self.tx() as con:
            row = con.execute("SELECT * FROM support_ticket_categories WHERE id=?", (category_id,)).fetchone()
            if not row:
                raise ValueError("دسته پیدا نشد.")
            new_value = 0 if row["is_active"] else 1
            con.execute("UPDATE support_ticket_categories SET is_active=? WHERE id=?", (new_value, category_id))
            self._log_admin(con, admin_id, "toggle_ticket_category", None, f"category_id={category_id};is_active={new_value}")

    def create_ticket(self, user_id: int, category_id: int, subject: str = "") -> int:
        subject = str(subject or "").strip()[:120]
        with self.tx() as con:
            category = con.execute("SELECT id FROM support_ticket_categories WHERE id=? AND is_active=1", (category_id,)).fetchone()
            if not category:
                raise ValueError("دسته‌بندی پشتیبانی معتبر نیست.")
            cur = con.execute(
                "INSERT INTO support_tickets(user_id, category_id, status, subject, created_at, updated_at) VALUES(?,?, 'open', ?, ?, ?)",
                (user_id, category_id, subject, now_iso(), now_iso()),
            )
            return int(cur.lastrowid)

    def add_ticket_message(self, ticket_id: int, sender_id: int, sender_role: str, text: str | None = None, file_id: str | None = None, message_type: str = "text") -> int:
        if sender_role not in {"user", "admin"}:
            raise ValueError("نقش فرستنده معتبر نیست.")
        if message_type not in {"text", "photo"}:
            raise ValueError("فقط متن و عکس در تیکت پشتیبانی پشتیبانی می‌شود.")
        with self.tx() as con:
            ticket = con.execute("SELECT * FROM support_tickets WHERE id=?", (ticket_id,)).fetchone()
            if not ticket:
                raise ValueError("تیکت پیدا نشد.")
            if ticket["status"] == "closed":
                raise ValueError("این تیکت بسته شده است.")
            cur = con.execute(
                "INSERT INTO support_ticket_messages(ticket_id, sender_id, sender_role, message_type, text, file_id, created_at) VALUES(?,?,?,?,?,?,?)",
                (ticket_id, sender_id, sender_role, message_type, text, file_id, now_iso()),
            )
            con.execute("UPDATE support_tickets SET updated_at=? WHERE id=?", (now_iso(), ticket_id))
            return int(cur.lastrowid)

    def get_ticket(self, ticket_id: int) -> sqlite3.Row | None:
        with self.tx() as con:
            return con.execute(
                "SELECT t.*, c.title AS category_title, p.nickname, u.username, u.first_name FROM support_tickets t LEFT JOIN support_ticket_categories c ON c.id=t.category_id LEFT JOIN profiles p ON p.user_id=t.user_id LEFT JOIN users u ON u.tg_id=t.user_id WHERE t.id=?",
                (ticket_id,),
            ).fetchone()

    def get_ticket_messages(self, ticket_id: int, limit: int = 30) -> list[sqlite3.Row]:
        with self.tx() as con:
            return con.execute("SELECT * FROM support_ticket_messages WHERE ticket_id=? ORDER BY id DESC LIMIT ?", (ticket_id, limit)).fetchall()[::-1]

    def list_tickets(self, status: str | None = None, category_id: int | None = None, user_id: int | None = None, limit: int = 30) -> list[sqlite3.Row]:
        conditions = []
        params: list[Any] = []
        if status:
            conditions.append("t.status=?")
            params.append(status)
        if category_id:
            conditions.append("t.category_id=?")
            params.append(category_id)
        if user_id:
            conditions.append("t.user_id=?")
            params.append(user_id)
        where = "WHERE " + " AND ".join(conditions) if conditions else ""
        params.append(limit)
        with self.tx() as con:
            return con.execute(
                f"SELECT t.*, c.title AS category_title, p.nickname, u.username, u.first_name, (SELECT COUNT(*) FROM support_ticket_messages m WHERE m.ticket_id=t.id) AS message_count FROM support_tickets t LEFT JOIN support_ticket_categories c ON c.id=t.category_id LEFT JOIN profiles p ON p.user_id=t.user_id LEFT JOIN users u ON u.tg_id=t.user_id {where} ORDER BY t.updated_at DESC LIMIT ?",
                tuple(params),
            ).fetchall()

    def close_ticket(self, admin_id: int, ticket_id: int) -> None:
        with self.tx() as con:
            ticket = con.execute("SELECT * FROM support_tickets WHERE id=?", (ticket_id,)).fetchone()
            if not ticket:
                raise ValueError("تیکت پیدا نشد.")
            con.execute("UPDATE support_tickets SET status='closed', closed_at=?, closed_by=?, updated_at=? WHERE id=?", (now_iso(), admin_id, now_iso(), ticket_id))
            self._log_admin(con, admin_id, "close_ticket", ticket["user_id"], f"ticket_id={ticket_id}")

    def reopen_ticket(self, admin_id: int, ticket_id: int) -> None:
        with self.tx() as con:
            ticket = con.execute("SELECT * FROM support_tickets WHERE id=?", (ticket_id,)).fetchone()
            if not ticket:
                raise ValueError("تیکت پیدا نشد.")
            con.execute("UPDATE support_tickets SET status='open', closed_at=NULL, closed_by=NULL, updated_at=? WHERE id=?", (now_iso(), ticket_id))
            self._log_admin(con, admin_id, "reopen_ticket", ticket["user_id"], f"ticket_id={ticket_id}")

    def update_ticket_status(self, admin_id: int, ticket_id: int, status: str) -> None:
        allowed = {"open", "reviewing", "waiting_user", "closed"}
        if status not in allowed:
            raise ValueError("وضعیت تیکت معتبر نیست.")
        with self.tx() as con:
            ticket = con.execute("SELECT * FROM support_tickets WHERE id=?", (ticket_id,)).fetchone()
            if not ticket:
                raise ValueError("تیکت پیدا نشد.")
            if status == "closed":
                con.execute("UPDATE support_tickets SET status=?, closed_at=?, closed_by=?, updated_at=? WHERE id=?", (status, now_iso(), admin_id, now_iso(), ticket_id))
            else:
                con.execute("UPDATE support_tickets SET status=?, closed_at=NULL, closed_by=NULL, updated_at=? WHERE id=?", (status, now_iso(), ticket_id))
            self._log_admin(con, admin_id, "update_ticket_status", ticket["user_id"], f"ticket_id={ticket_id};status={status}")

    def update_ticket_priority(self, admin_id: int, ticket_id: int, priority: str) -> None:
        allowed = {"low", "normal", "high", "urgent"}
        if priority not in allowed:
            raise ValueError("اولویت معتبر نیست.")
        with self.tx() as con:
            ticket = con.execute("SELECT * FROM support_tickets WHERE id=?", (ticket_id,)).fetchone()
            if not ticket:
                raise ValueError("تیکت پیدا نشد.")
            con.execute("UPDATE support_tickets SET priority=?, updated_at=? WHERE id=?", (priority, now_iso(), ticket_id))
            self._log_admin(con, admin_id, "update_ticket_priority", ticket["user_id"], f"ticket_id={ticket_id};priority={priority}")

    def set_ticket_internal_note(self, admin_id: int, ticket_id: int, note: str) -> None:
        with self.tx() as con:
            ticket = con.execute("SELECT * FROM support_tickets WHERE id=?", (ticket_id,)).fetchone()
            if not ticket:
                raise ValueError("تیکت پیدا نشد.")
            con.execute("UPDATE support_tickets SET internal_note=?, updated_at=? WHERE id=?", (str(note).strip()[:1000], now_iso(), ticket_id))
            self._log_admin(con, admin_id, "set_ticket_internal_note", ticket["user_id"], f"ticket_id={ticket_id}")

    def users_incomplete_profiles(self, limit: int = 50) -> list[sqlite3.Row]:
        with self.tx() as con:
            return con.execute(
                """
                SELECT u.tg_id, u.first_name, u.username, u.created_at, u.last_active, p.status, p.nickname
                FROM users u LEFT JOIN profiles p ON p.user_id=u.tg_id
                WHERE u.is_admin=0 AND u.is_banned=0 AND (p.user_id IS NULL OR p.status IN ('draft','pending','rejected'))
                ORDER BY u.created_at DESC LIMIT ?
                """,
                (limit,),
            ).fetchall()

    def vip_expiring_users(self, days: int = 3, limit: int = 50) -> list[sqlite3.Row]:
        with self.tx() as con:
            return con.execute(
                """
                SELECT u.tg_id, u.first_name, u.username, u.vip_until, p.nickname
                FROM users u LEFT JOIN profiles p ON p.user_id=u.tg_id
                WHERE u.is_banned=0 AND u.vip_until IS NOT NULL
                  AND datetime(u.vip_until)>datetime('now')
                  AND datetime(u.vip_until)<=datetime('now', ?)
                ORDER BY datetime(u.vip_until) ASC LIMIT ?
                """,
                (f"+{int(days)} days", limit),
            ).fetchall()

    def vip_expired_users(self, limit: int = 50) -> list[sqlite3.Row]:
        with self.tx() as con:
            return con.execute(
                """
                SELECT u.tg_id, u.first_name, u.username, u.vip_until, p.nickname
                FROM users u LEFT JOIN profiles p ON p.user_id=u.tg_id
                WHERE u.is_banned=0 AND u.vip_until IS NOT NULL AND datetime(u.vip_until)<=datetime('now')
                ORDER BY datetime(u.vip_until) DESC LIMIT ?
                """,
                (limit,),
            ).fetchall()

    def purge_old_chat_messages(self, admin_id: int | None, days: int) -> int:
        days = int(days)
        if days < 1:
            raise ValueError("روز نگهداری باید حداقل ۱ باشد.")
        with self.tx() as con:
            cur = con.execute(
                "DELETE FROM messages WHERE datetime(created_at) < datetime('now', ?)",
                (f"-{days} days",),
            )
            deleted = int(cur.rowcount or 0)
            if admin_id is not None:
                self._log_admin(con, admin_id, "purge_old_chat_messages", None, f"days={days};deleted={deleted}")
            return deleted

    def accept_rules(self, user_id: int, version: str) -> None:
        with self.tx() as con:
            con.execute("UPDATE users SET rules_version=?, rules_accepted_at=? WHERE tg_id=?", (version, now_iso(), user_id))

    def support_stats(self) -> dict[str, int]:
        with self.tx() as con:
            def one(q: str) -> int:
                return int(con.execute(q).fetchone()[0])
            return {
                "open": one("SELECT COUNT(*) FROM support_tickets WHERE status='open'"),
                "closed": one("SELECT COUNT(*) FROM support_tickets WHERE status='closed'"),
                "categories": one("SELECT COUNT(*) FROM support_ticket_categories"),
                "payment_receipts": one("SELECT COUNT(*) FROM payment_receipts WHERE status='pending'"),
            }

    def stats(self) -> dict[str, int]:
        with self.tx() as con:
            def one(q: str) -> int:
                return int(con.execute(q).fetchone()[0])
            return {
                "users": one("SELECT COUNT(*) FROM users"),
                "approved_profiles": one("SELECT COUNT(*) FROM profiles WHERE status='approved'"),
                "pending_profiles": one("SELECT COUNT(*) FROM profiles WHERE status='pending'"),
                "disabled_profiles": one("SELECT COUNT(*) FROM profiles WHERE status='disabled'"),
                "banned_users": one("SELECT COUNT(*) FROM users WHERE is_banned=1"),
                "vip_users": one("SELECT COUNT(*) FROM users WHERE vip_until IS NOT NULL AND datetime(vip_until)>datetime('now')"),
                "matches": one("SELECT COUNT(*) FROM matches"),
                "active_chats": one("SELECT COUNT(*) FROM chats WHERE status='active'"),
                "messages": one("SELECT COUNT(*) FROM messages"),
                "open_reports": one("SELECT COUNT(*) FROM reports WHERE status='open'"),
                "blocked_media": one("SELECT COUNT(*) FROM messages WHERE message_type LIKE '%blocked%'"),
                "required_channels": one("SELECT COUNT(*) FROM required_channels"),
                "discount_codes": one("SELECT COUNT(*) FROM discount_codes"),
                "crm_events": one("SELECT COUNT(*) FROM crm_events"),
                "support_open": one("SELECT COUNT(*) FROM support_tickets WHERE status='open'"),
                "payment_pending": one("SELECT COUNT(*) FROM payment_receipts WHERE status='pending'"),
            }

    def all_user_ids(self) -> list[int]:
        with self.tx() as con:
            return [int(r["tg_id"]) for r in con.execute("SELECT tg_id FROM users WHERE is_banned=0").fetchall()]

    def backup_database(self, out_dir: str | Path) -> Path:
        out_path = Path(out_dir) / f"dating_bot_backup_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S')}.sqlite3"
        with self._lock:
            copy2(self.path, out_path)
        return out_path

    def _log_admin(self, con: sqlite3.Connection, admin_id: int, action: str, target_user_id: int | None, meta: str | None) -> None:
        con.execute(
            "INSERT INTO admin_logs(admin_id, action, target_user_id, meta, created_at) VALUES(?,?,?,?,?)",
            (admin_id, action, target_user_id, meta, now_iso()),
        )
