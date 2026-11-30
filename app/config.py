import os
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _parse_ids(value: str) -> frozenset[int]:
    return frozenset(int(x) for x in value.replace(" ", "").split(",") if x.strip().lstrip("-").isdigit())


@dataclass(frozen=True)
class Config:
    bot_token: str
    super_admins: frozenset[int]
    university: str
    db_path: str
    daily_limit: int
    tz: timezone


def _load() -> Config:
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("BOT_TOKEN .env faylida ko'rsatilmagan")
    db_path = os.getenv("DB_PATH", "bot.db").strip()
    if not os.path.isabs(db_path):
        db_path = str(BASE_DIR / db_path)
    return Config(
        bot_token=token,
        super_admins=_parse_ids(os.getenv("SUPER_ADMIN_IDS", "")),
        university=os.getenv("UNIVERSITY_NAME", "Universitet").strip() or "Universitet",
        db_path=db_path,
        daily_limit=int(os.getenv("DAILY_LIMIT", "5")),
        tz=timezone(timedelta(hours=int(os.getenv("TZ_OFFSET", "5")))),
    )


config = _load()


def now() -> datetime:
    return datetime.now(config.tz)


def fmt(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def now_str() -> str:
    return fmt(now())
