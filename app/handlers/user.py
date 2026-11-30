from html import escape

from aiogram import F, Router
from aiogram.filters import CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app import db
from app.config import config
from app.keyboards import LangCB, MyCB, RateCB, lang_kb, main_menu, my_detail_kb, my_list_kb
from app.services import refresh_cards, user_detail
from app.texts import LANGS, t, variants

router = Router(name="user")


async def send_welcome(message: Message, lang: str, is_admin: bool, name: str) -> None:
    await message.answer(
        t(lang, "welcome", name=escape(name), univ=escape(config.university)),
        reply_markup=main_menu(lang, is_admin),
    )


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, lang: str, has_lang: bool, is_admin: bool) -> None:
    await state.clear()
    if not has_lang:
        await message.answer(t(lang, "choose_lang"), reply_markup=lang_kb())
        return
    await send_welcome(message, lang, is_admin, message.from_user.first_name)


@router.message(F.text.in_(variants("btn_lang")))
async def change_lang(message: Message, lang: str) -> None:
    await message.answer(t(lang, "choose_lang"), reply_markup=lang_kb())


@router.callback_query(LangCB.filter(F.code.in_(LANGS)))
async def set_lang(cb: CallbackQuery, callback_data: LangCB, state: FSMContext, has_lang: bool, is_admin: bool) -> None:
    lang = callback_data.code
    await db.set_lang(cb.from_user.id, lang)
    await state.clear()
    await cb.answer(t(lang, "lang_set"))
    try:
        await cb.message.delete()
    except Exception:
        pass
    if has_lang:
        await cb.message.answer(t(lang, "lang_set"), reply_markup=main_menu(lang, is_admin))
    else:
        await send_welcome(cb.message, lang, is_admin, cb.from_user.first_name)


@router.message(F.text.in_(variants("btn_info")))
async def info(message: Message, lang: str) -> None:
    await message.answer(t(lang, "info", univ=escape(config.university), limit=config.daily_limit))


async def _my_list(user_id: int, lang: str) -> tuple[str, object]:
    appeals = await db.user_appeals(user_id, 10)
    if not appeals:
        return t(lang, "my_empty"), None
    return t(lang, "my_list", n=len(appeals)), my_list_kb(appeals, lang)


@router.message(F.text.in_(variants("btn_my")))
async def my_appeals(message: Message, lang: str) -> None:
    text, kb = await _my_list(message.from_user.id, lang)
    await message.answer(text, reply_markup=kb)


@router.callback_query(MyCB.filter())
async def my_appeal_detail(cb: CallbackQuery, callback_data: MyCB, lang: str) -> None:
    if callback_data.id == 0:
        text, kb = await _my_list(cb.from_user.id, lang)
    else:
        a = await db.get_appeal(callback_data.id)
        if not a or a["user_id"] != cb.from_user.id:
            await cb.answer(t(lang, "expired"), show_alert=True)
            return
        text = user_detail(a, await db.get_logs(a["id"], "reply"), lang)
        kb = my_detail_kb(a, lang)
    await cb.message.edit_text(text, reply_markup=kb)
    await cb.answer()


@router.callback_query(RateCB.filter(F.score.in_({1, 2, 3, 4, 5})))
async def rate(cb: CallbackQuery, callback_data: RateCB, lang: str) -> None:
    ok = await db.set_rating(callback_data.id, cb.from_user.id, callback_data.score)
    if not ok:
        await cb.answer(t(lang, "already_rated"), show_alert=True)
        return
    await cb.answer(t(lang, "rated"))
    await cb.message.edit_text(f"{t(lang, 'rated')}\n\n🆔 #{callback_data.id} — {'⭐' * callback_data.score}")
    # Admin kartochkalarida bahoni ko'rsatish
    await refresh_cards(cb.bot, callback_data.id)


@router.message(StateFilter(None))
async def fallback(message: Message, lang: str, has_lang: bool, is_admin: bool) -> None:
    if not has_lang:
        await message.answer(t(lang, "choose_lang"), reply_markup=lang_kb())
        return
    await message.answer(t(lang, "use_menu"), reply_markup=main_menu(lang, is_admin))


@router.callback_query()
async def stale_callback(cb: CallbackQuery, lang: str) -> None:
    await cb.answer(t(lang, "expired"), show_alert=True)
