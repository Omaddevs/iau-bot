from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.filters import BaseFilter
from aiogram.types import TelegramObject, User

from app import db
from app.config import config


class UserMiddleware(BaseMiddleware):
    """Har bir xabarda foydalanuvchini bazaga yozadi va handlerlarga `lang`, `is_admin` uzatadi."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user: User | None = data.get("event_from_user")
        if user and not user.is_bot:
            row = await db.upsert_user(user.id, user.full_name, user.username)
            data["lang"] = row.get("lang") or "uz"
            data["has_lang"] = row.get("lang") is not None
            data["is_admin"] = await db.is_admin(user.id)
            data["is_operator"] = await db.is_operator(user.id)
        else:
            data["lang"], data["has_lang"], data["is_admin"], data["is_operator"] = "uz", False, False, False
        return await handler(event, data)


class IsAdmin(BaseFilter):
    async def __call__(self, event: TelegramObject, is_admin: bool = False) -> bool:
        return is_admin


class IsOperator(BaseFilter):
    """Murojaatlar bilan ishlovchi admin (admin panel orqali qo'shilgan, bosh admin emas)."""

    async def __call__(self, event: TelegramObject, is_operator: bool = False) -> bool:
        return is_operator


def is_super(user_id: int) -> bool:
    return user_id in config.super_admins
