"""SQLite ma'lumotlar bazasi bilan ishlash."""
from datetime import timedelta
from typing import Any

import aiosqlite

from app.config import config, fmt, now, now_str

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id    INTEGER PRIMARY KEY,
    full_name  TEXT,
    username   TEXT,
    lang       TEXT,
    created_at TEXT NOT NULL,
    last_seen  TEXT
);
CREATE TABLE IF NOT EXISTS admins (
    user_id    INTEGER PRIMARY KEY,
    added_by   INTEGER,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS appeals (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id      INTEGER NOT NULL,
    type         TEXT NOT NULL,              -- complaint | suggestion
    category     TEXT NOT NULL,
    is_anonymous INTEGER NOT NULL DEFAULT 0,
    full_name    TEXT,
    phone        TEXT,
    faculty      TEXT,
    tg_name      TEXT,
    tg_username  TEXT,
    lang         TEXT,
    text         TEXT NOT NULL,
    file_id      TEXT,
    file_type    TEXT,
    status       TEXT NOT NULL DEFAULT 'new',
    rating       INTEGER,
    created_at   TEXT NOT NULL,
    updated_at   TEXT NOT NULL,
    closed_at    TEXT
);
CREATE INDEX IF NOT EXISTS idx_appeals_user   ON appeals(user_id);
CREATE INDEX IF NOT EXISTS idx_appeals_status ON appeals(status);
CREATE TABLE IF NOT EXISTS appeal_logs (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    appeal_id  INTEGER NOT NULL,
    admin_id   INTEGER,
    action     TEXT NOT NULL,                -- status | reply
    value      TEXT,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_logs_appeal ON appeal_logs(appeal_id);
CREATE TABLE IF NOT EXISTS notif_messages (
    appeal_id  INTEGER NOT NULL,
    chat_id    INTEGER NOT NULL,
    message_id INTEGER NOT NULL,
    PRIMARY KEY (appeal_id, chat_id, message_id)
);
"""

DB = config.db_path


async def _exec(query: str, params: tuple = ()) -> int:
    async with aiosqlite.connect(DB) as db:
        cur = await db.execute(query, params)
        await db.commit()
        return cur.lastrowid


async def _one(query: str, params: tuple = ()) -> dict[str, Any] | None:
    async with aiosqlite.connect(DB) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(query, params) as cur:
            row = await cur.fetchone()
            return dict(row) if row else None


async def _all(query: str, params: tuple = ()) -> list[dict[str, Any]]:
    async with aiosqlite.connect(DB) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(query, params) as cur:
            return [dict(r) for r in await cur.fetchall()]


async def _scalar(query: str, params: tuple = ()) -> Any:
    async with aiosqlite.connect(DB) as db:
        async with db.execute(query, params) as cur:
            row = await cur.fetchone()
            return row[0] if row else None


async def init_db() -> None:
    async with aiosqlite.connect(DB) as db:
        await db.execute("PRAGMA journal_mode=WAL")
        await db.executescript(SCHEMA)
        await db.commit()


# ---------------------------------------------------------------- users
async def upsert_user(user_id: int, full_name: str, username: str | None) -> dict:
    ts = now_str()
    await _exec(
        """INSERT INTO users(user_id, full_name, username, created_at, last_seen)
           VALUES (?, ?, ?, ?, ?)
           ON CONFLICT(user_id) DO UPDATE SET full_name=excluded.full_name,
               username=excluded.username, last_seen=excluded.last_seen""",
        (user_id, full_name, username, ts, ts),
    )
    return await get_user(user_id)


async def get_user(user_id: int) -> dict | None:
    return await _one("SELECT * FROM users WHERE user_id=?", (user_id,))


async def set_lang(user_id: int, lang: str) -> None:
    await _exec("UPDATE users SET lang=? WHERE user_id=?", (lang, user_id))


async def all_user_ids() -> list[int]:
    return [r["user_id"] for r in await _all("SELECT user_id FROM users")]


# ---------------------------------------------------------------- admins
async def is_admin(user_id: int) -> bool:
    if user_id in config.super_admins:
        return True
    return bool(await _scalar("SELECT 1 FROM admins WHERE user_id=?", (user_id,)))


async def is_operator(user_id: int) -> bool:
    """Murojaatlarni qabul qiluvchi admin: admins jadvalidagi (bosh admin emas)."""
    if user_id in config.super_admins:
        return False
    return bool(await _scalar("SELECT 1 FROM admins WHERE user_id=?", (user_id,)))


async def operator_ids() -> set[int]:
    rows = await _all("SELECT user_id FROM admins")
    return {r["user_id"] for r in rows} - set(config.super_admins)


async def admin_ids() -> set[int]:
    rows = await _all("SELECT user_id FROM admins")
    return set(config.super_admins) | {r["user_id"] for r in rows}


async def add_admin(user_id: int, added_by: int) -> bool:
    if await is_admin(user_id):
        return False
    await _exec("INSERT INTO admins(user_id, added_by, created_at) VALUES (?, ?, ?)", (user_id, added_by, now_str()))
    return True


async def remove_admin(user_id: int) -> None:
    await _exec("DELETE FROM admins WHERE user_id=?", (user_id,))


async def list_admins() -> list[dict]:
    result = []
    for uid in sorted(await admin_ids()):
        u = await get_user(uid) or {}
        result.append({
            "user_id": uid,
            "full_name": u.get("full_name"),
            "username": u.get("username"),
            "is_super": uid in config.super_admins,
        })
    return result


# ---------------------------------------------------------------- appeals
async def create_appeal(**f: Any) -> int:
    ts = now_str()
    return await _exec(
        """INSERT INTO appeals(user_id, type, category, is_anonymous, full_name, phone, faculty,
               tg_name, tg_username, lang, text, file_id, file_type, status, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'new', ?, ?)""",
        (f["user_id"], f["type"], f["category"], int(f["is_anonymous"]), f.get("full_name"), f.get("phone"),
         f.get("faculty"), f.get("tg_name"), f.get("tg_username"), f.get("lang"), f["text"],
         f.get("file_id"), f.get("file_type"), ts, ts),
    )


async def get_appeal(appeal_id: int) -> dict | None:
    return await _one("SELECT * FROM appeals WHERE id=?", (appeal_id,))


async def count_user_appeals_last_day(user_id: int) -> int:
    since = fmt(now() - timedelta(days=1))
    return await _scalar("SELECT COUNT(*) FROM appeals WHERE user_id=? AND created_at>=?", (user_id, since))


async def user_appeals(user_id: int, limit: int = 10) -> list[dict]:
    return await _all("SELECT * FROM appeals WHERE user_id=? ORDER BY id DESC LIMIT ?", (user_id, limit))


async def set_status(appeal_id: int, status: str, admin_id: int) -> None:
    ts = now_str()
    closed = ts if status in ("resolved", "rejected") else None
    await _exec("UPDATE appeals SET status=?, updated_at=?, closed_at=? WHERE id=?", (status, ts, closed, appeal_id))
    await _exec("INSERT INTO appeal_logs(appeal_id, admin_id, action, value, created_at) VALUES (?, ?, 'status', ?, ?)",
                (appeal_id, admin_id, status, ts))


async def add_reply(appeal_id: int, admin_id: int, text: str) -> None:
    ts = now_str()
    await _exec("INSERT INTO appeal_logs(appeal_id, admin_id, action, value, created_at) VALUES (?, ?, 'reply', ?, ?)",
                (appeal_id, admin_id, text, ts))
    await _exec("UPDATE appeals SET updated_at=? WHERE id=?", (ts, appeal_id))


async def get_logs(appeal_id: int, action: str | None = None) -> list[dict]:
    q = """SELECT l.*, u.full_name AS admin_name FROM appeal_logs l
           LEFT JOIN users u ON u.user_id = l.admin_id WHERE l.appeal_id=?"""
    params: tuple = (appeal_id,)
    if action:
        q += " AND l.action=?"
        params += (action,)
    return await _all(q + " ORDER BY l.id", params)


async def set_rating(appeal_id: int, user_id: int, score: int) -> bool:
    async with aiosqlite.connect(DB) as db:
        cur = await db.execute(
            "UPDATE appeals SET rating=? WHERE id=? AND user_id=? AND rating IS NULL AND status='resolved'",
            (score, appeal_id, user_id))
        await db.commit()
        return cur.rowcount > 0


async def count_by_status() -> dict[str, int]:
    rows = await _all("SELECT status, COUNT(*) AS c FROM appeals GROUP BY status")
    return {r["status"]: r["c"] for r in rows}


async def count_appeals(status: str | None = None) -> int:
    if status:
        return await _scalar("SELECT COUNT(*) FROM appeals WHERE status=?", (status,))
    return await _scalar("SELECT COUNT(*) FROM appeals")


async def list_appeals(status: str | None, offset: int, limit: int) -> list[dict]:
    if status:
        return await _all("SELECT * FROM appeals WHERE status=? ORDER BY id DESC LIMIT ? OFFSET ?",
                          (status, limit, offset))
    return await _all("SELECT * FROM appeals ORDER BY id DESC LIMIT ? OFFSET ?", (limit, offset))


async def all_appeals() -> list[dict]:
    return await _all("SELECT * FROM appeals ORDER BY id")


def _filter_sql(f: dict) -> tuple[str, list]:
    """Eksport filtri -> SQL WHERE. f: type, status, cat, anon, date_from, date_to."""
    where, params = [], []
    if f.get("type", "all") != "all":
        where.append("a.type=?"); params.append(f["type"])
    if f.get("status", "all") != "all":
        where.append("a.status=?"); params.append(f["status"])
    if f.get("cat", "all") != "all":
        where.append("a.category=?"); params.append(f["cat"])
    if f.get("anon", "all") == "anon":
        where.append("a.is_anonymous=1")
    elif f.get("anon", "all") == "named":
        where.append("a.is_anonymous=0")
    if f.get("date_from"):
        where.append("a.created_at>=?"); params.append(f["date_from"])
    if f.get("date_to"):
        where.append("a.created_at<?"); params.append(f["date_to"])
    return (" WHERE " + " AND ".join(where)) if where else "", params


async def count_filtered(f: dict) -> int:
    w, p = _filter_sql(f)
    return await _scalar(f"SELECT COUNT(*) FROM appeals a{w}", tuple(p))


async def query_filtered(f: dict) -> list[dict]:
    w, p = _filter_sql(f)
    return await _all(
        f"""SELECT a.*,
               (SELECT COUNT(*) FROM appeal_logs l WHERE l.appeal_id=a.id AND l.action='reply') AS replies_count,
               (SELECT l.value FROM appeal_logs l WHERE l.appeal_id=a.id AND l.action='reply'
                ORDER BY l.id DESC LIMIT 1) AS last_reply
            FROM appeals a{w} ORDER BY a.id""", tuple(p))


async def logs_for(appeal_ids: list[int]) -> list[dict]:
    if not appeal_ids:
        return []
    marks = ",".join("?" * len(appeal_ids))
    return await _all(
        f"""SELECT l.*, u.full_name AS admin_name FROM appeal_logs l
            LEFT JOIN users u ON u.user_id=l.admin_id
            WHERE l.appeal_id IN ({marks}) ORDER BY l.appeal_id, l.id""", tuple(appeal_ids))


async def save_notif(appeal_id: int, chat_id: int, message_id: int) -> None:
    await _exec("INSERT OR IGNORE INTO notif_messages VALUES (?, ?, ?)", (appeal_id, chat_id, message_id))


async def get_notifs(appeal_id: int) -> list[dict]:
    return await _all("SELECT chat_id, message_id FROM notif_messages WHERE appeal_id=?", (appeal_id,))


# ---------------------------------------------------------------- statistics
async def stats() -> dict[str, Any]:
    n = now()
    today = n.strftime("%Y-%m-%d 00:00:00")
    d7 = fmt(n - timedelta(days=7))
    d30 = fmt(n - timedelta(days=30))
    s: dict[str, Any] = {
        "users": await _scalar("SELECT COUNT(*) FROM users"),
        "users_today": await _scalar("SELECT COUNT(*) FROM users WHERE created_at>=?", (today,)),
        "total": await _scalar("SELECT COUNT(*) FROM appeals"),
        "today": await _scalar("SELECT COUNT(*) FROM appeals WHERE created_at>=?", (today,)),
        "week": await _scalar("SELECT COUNT(*) FROM appeals WHERE created_at>=?", (d7,)),
        "month": await _scalar("SELECT COUNT(*) FROM appeals WHERE created_at>=?", (d30,)),
        "anonymous": await _scalar("SELECT COUNT(*) FROM appeals WHERE is_anonymous=1"),
        "by_type": {r["type"]: r["c"] for r in await _all("SELECT type, COUNT(*) c FROM appeals GROUP BY type")},
        "by_status": await count_by_status(),
        "by_category": [(r["category"], r["c"]) for r in await _all(
            "SELECT category, COUNT(*) c FROM appeals GROUP BY category ORDER BY c DESC")],
        "by_lang": {r["lang"]: r["c"] for r in await _all(
            "SELECT lang, COUNT(*) c FROM users WHERE lang IS NOT NULL GROUP BY lang")},
        "avg_rating": await _scalar("SELECT AVG(rating) FROM appeals WHERE rating IS NOT NULL"),
        "rated": await _scalar("SELECT COUNT(*) FROM appeals WHERE rating IS NOT NULL"),
        "avg_hours": await _scalar(
            "SELECT AVG((julianday(closed_at) - julianday(created_at)) * 24) FROM appeals "
            "WHERE status='resolved' AND closed_at IS NOT NULL"),
        "replies": await _scalar("SELECT COUNT(*) FROM appeal_logs WHERE action='reply'"),
    }
    return s
