"""Shikoyat / taklif yuborish jarayoni (FSM)."""
import re
from html import escape

from aiogram import Bot, F, Router
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from app import db
from app.config import config
from app.keyboards import (AnonCB, CatCB, ConfirmCB, anon_kb, cancel_kb, categories_kb, confirm_kb, main_menu,
                           phone_kb)
from app.services import notify_admins
from app.states import AppealForm
from app.texts import CATEGORIES, t, variants

router = Router(name="appeal")

MIN_TEXT, MAX_TEXT = 10, 3000
PHONE_RE = re.compile(r"^\+?\d{9,15}$")


# ---------------------------------------------------------------- cancel (har qanday holatda)
@router.message(F.text.in_(variants("btn_cancel")))
async def cancel(message: Message, state: FSMContext, lang: str, is_admin: bool) -> None:
    await state.clear()
    await message.answer(t(lang, "cancelled"), reply_markup=main_menu(lang, is_admin))


# ---------------------------------------------------------------- start
@router.message(F.text.in_(variants("btn_complaint") | variants("btn_suggestion")))
async def start_appeal(message: Message, state: FSMContext, lang: str) -> None:
    if await db.count_user_appeals_last_day(message.from_user.id) >= config.daily_limit:
        await message.answer(t(lang, "limit_reached", n=config.daily_limit))
        return
    kind = "complaint" if message.text in variants("btn_complaint") else "suggestion"
    await state.clear()
    await state.update_data(type=kind)
    # 1-qadam: avval anonimlik va xavfsizlik haqida
    await state.set_state(AppealForm.anonymous)
    await message.answer(t(lang, f"start_{kind}"), reply_markup=cancel_kb(lang))
    await message.answer(t(lang, "ask_anonymous"), reply_markup=anon_kb(lang))


@router.callback_query(AppealForm.anonymous, AnonCB.filter())
async def choose_anonymous(cb: CallbackQuery, callback_data: AnonCB, state: FSMContext, lang: str) -> None:
    anon = bool(callback_data.value)
    await state.update_data(is_anonymous=anon)
    await cb.message.edit_text(t(lang, "anon_chosen_yes" if anon else "anon_chosen_no"))
    await cb.answer()
    # 2-qadam: kategoriya
    await state.set_state(AppealForm.category)
    await cb.message.answer(t(lang, "choose_category"), reply_markup=categories_kb(lang))


@router.callback_query(AppealForm.category, CatCB.filter(F.key.in_(CATEGORIES)))
async def choose_category(cb: CallbackQuery, callback_data: CatCB, state: FSMContext, lang: str) -> None:
    await state.update_data(category=callback_data.key)
    await cb.message.edit_text(t(lang, "category_chosen", cat=t(lang, f"cat_{callback_data.key}")))
    await cb.answer()
    data = await state.get_data()
    if data.get("is_anonymous"):
        await ask_text(cb.message, state, lang)
    else:
        await state.set_state(AppealForm.full_name)
        await cb.message.answer(t(lang, "ask_name"), reply_markup=cancel_kb(lang))


@router.message(AppealForm.full_name, F.text)
async def get_name(message: Message, state: FSMContext, lang: str) -> None:
    name = " ".join(message.text.split())
    if not 3 <= len(name) <= 100:
        await message.answer(t(lang, "bad_name"))
        return
    await state.update_data(full_name=name)
    await state.set_state(AppealForm.phone)
    await message.answer(t(lang, "ask_phone"), reply_markup=phone_kb(lang))


@router.message(AppealForm.phone, F.contact | F.text)
async def get_phone(message: Message, state: FSMContext, lang: str) -> None:
    if message.contact:
        phone = message.contact.phone_number
    else:
        phone = re.sub(r"[\s\-()]", "", message.text)
    if not PHONE_RE.match(phone):
        await message.answer(t(lang, "bad_phone"))
        return
    if not phone.startswith("+"):
        phone = "+" + phone
    await state.update_data(phone=phone)
    await state.set_state(AppealForm.faculty)
    await message.answer(t(lang, "ask_faculty"), reply_markup=cancel_kb(lang))


@router.message(AppealForm.faculty, F.text)
async def get_faculty(message: Message, state: FSMContext, lang: str) -> None:
    faculty = " ".join(message.text.split())
    if not 2 <= len(faculty) <= 150:
        await message.answer(t(lang, "bad_faculty"))
        return
    await state.update_data(faculty=faculty)
    await ask_text(message, state, lang)


async def ask_text(message: Message, state: FSMContext, lang: str) -> None:
    data = await state.get_data()
    await state.set_state(AppealForm.text)
    await message.answer(t(lang, f"ask_text_{data['type']}"), reply_markup=cancel_kb(lang))


@router.message(AppealForm.text, F.text | F.photo | F.video | F.document)
async def get_text(message: Message, state: FSMContext, lang: str) -> None:
    file_id = file_type = None
    if message.photo:
        file_id, file_type = message.photo[-1].file_id, "photo"
    elif message.video:
        file_id, file_type = message.video.file_id, "video"
    elif message.document:
        file_id, file_type = message.document.file_id, "document"

    text = (message.text or message.caption or "").strip()
    if file_id and not text:
        await message.answer(t(lang, "media_no_caption"))
        return
    if len(text) < MIN_TEXT:
        await message.answer(t(lang, "text_too_short", n=MIN_TEXT))
        return
    if len(text) > MAX_TEXT:
        await message.answer(t(lang, "text_too_long", n=MAX_TEXT))
        return

    await state.update_data(text=text, file_id=file_id, file_type=file_type)
    data = await state.get_data()
    sender = t(lang, "anonymous") if data["is_anonymous"] else escape(data["full_name"])
    await state.set_state(AppealForm.confirm)
    await message.answer("👇", reply_markup=ReplyKeyboardRemove())
    await message.answer(
        t(lang, "preview",
          type=t(lang, f"type_{data['type']}"), category=t(lang, f"cat_{data['category']}"),
          sender=sender, file=t(lang, "file_yes" if file_id else "file_no"), text=escape(text)),
        reply_markup=confirm_kb(lang),
    )


@router.callback_query(AppealForm.confirm, ConfirmCB.filter())
async def confirm(cb: CallbackQuery, callback_data: ConfirmCB, state: FSMContext, bot: Bot,
                  lang: str, is_admin: bool) -> None:
    if callback_data.action != "send":
        await state.clear()
        await cb.message.edit_reply_markup(reply_markup=None)
        await cb.message.answer(t(lang, "cancelled"), reply_markup=main_menu(lang, is_admin))
        await cb.answer()
        return

    data = await state.get_data()
    await state.clear()
    if await db.count_user_appeals_last_day(cb.from_user.id) >= config.daily_limit:
        await cb.message.edit_reply_markup(reply_markup=None)
        await cb.message.answer(t(lang, "limit_reached", n=config.daily_limit), reply_markup=main_menu(lang, is_admin))
        await cb.answer()
        return

    appeal_id = await db.create_appeal(
        user_id=cb.from_user.id, type=data["type"], category=data["category"],
        is_anonymous=data["is_anonymous"], full_name=data.get("full_name"), phone=data.get("phone"),
        faculty=data.get("faculty"), tg_name=cb.from_user.full_name, tg_username=cb.from_user.username,
        lang=lang, text=data["text"], file_id=data.get("file_id"), file_type=data.get("file_type"),
    )
    await cb.message.edit_reply_markup(reply_markup=None)
    await cb.message.answer(t(lang, "submitted", id=appeal_id), reply_markup=main_menu(lang, is_admin))
    await cb.answer("✅")
    await notify_admins(bot, appeal_id)


# ---------------------------------------------------------------- noto'g'ri kiritishlar
@router.message(StateFilter(AppealForm.category, AppealForm.anonymous, AppealForm.confirm))
async def use_buttons(message: Message, lang: str) -> None:
    await message.answer(t(lang, "use_menu"))


@router.message(StateFilter(AppealForm.full_name, AppealForm.phone, AppealForm.faculty, AppealForm.text))
async def wrong_content(message: Message, lang: str) -> None:
    await message.answer(t(lang, "unsupported"))
