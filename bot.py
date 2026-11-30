import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramAPIError
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand, BotCommandScopeChat, BotCommandScopeDefault

from app import db
from app.config import config
from app.handlers import admin, appeal, user
from app.middlewares import UserMiddleware


async def set_commands(bot: Bot) -> None:
    for lang, start, cancel in (
        ("uz", "Botni ishga tushirish", "Bekor qilish"),
        ("ru", "Запустить бота", "Отмена"),
        ("en", "Start the bot", "Cancel"),
    ):
        await bot.set_my_commands([BotCommand(command="start", description=start)],
                                  scope=BotCommandScopeDefault(), language_code=lang)
    await bot.set_my_commands([BotCommand(command="start", description="Botni ishga tushirish")],
                              scope=BotCommandScopeDefault())
    for admin_id in await db.admin_ids():
        try:
            await bot.set_my_commands([
                BotCommand(command="start", description="Asosiy menyu"),
                BotCommand(command="admin", description="Admin panel"),
                BotCommand(command="cancel", description="Amalni bekor qilish"),
            ], scope=BotCommandScopeChat(chat_id=admin_id))
        except TelegramAPIError:
            pass


async def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s",
                        stream=sys.stdout)
    await db.init_db()

    bot = Bot(config.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML,
                                                             link_preview_is_disabled=True))
    dp = Dispatcher(storage=MemoryStorage())
    dp.message.outer_middleware(UserMiddleware())
    dp.callback_query.outer_middleware(UserMiddleware())
    # Tartib muhim: admin -> murojaat jarayoni -> umumiy foydalanuvchi
    dp.include_routers(admin.router, appeal.router, user.router)

    await set_commands(bot)
    me = await bot.get_me()
    logging.info("Bot ishga tushdi: @%s", me.username)
    await bot.delete_webhook(drop_pending_updates=False)
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Bot to'xtatildi")
