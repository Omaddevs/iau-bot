"""Admin panel: murojaatlarni boshqarish, statistika, adminlar, xabar tarqatish, eksport."""
import asyncio
import logging
import math
import re
from datetime import datetime
from html import escape

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramAPIError, TelegramForbiddenError, TelegramRetryAfter
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app import db
from app import excel as xl
from app.config import config, now
from app.keyboards import (A_ADMINS, A_ALL, A_BROADCAST, A_EXIT, A_EXPORT, A_NEW, A_PANEL, A_SEARCH, A_STATS,
                           AdminCB, AppealCB, ExportCB, ListCB, admin_cancel_kb, admin_menu, admins_kb,
                           broadcast_confirm_kb, filters_kb, list_kb, main_menu, owner_menu, rating_kb)
from app.middlewares import IsAdmin, IsOperator, is_super
from app.services import SEP, card_for, dt, refresh_cards, send_file
from app.states import AdminForm
from app.texts import CATEGORIES, LANG_NAMES, STATUSES, t

log = logging.getLogger(__name__)
router = Router(name="admin")
router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())
# Murojaatlar bilan ishlash — faqat operator-adminlar (bosh admin emas)
ops = Router(name="operator")
ops.message.filter(IsOperator())
ops.callback_query.filter(IsOperator())
router.include_router(ops)

PAGE_SIZE = 8
MENU = {A_PANEL, A_STATS, A_NEW, A_ALL, A_SEARCH, A_ADMINS, A_BROADCAST, A_EXPORT, A_EXIT}
NOT_MENU = ~F.text.in_(MENU)


# ================================================================ menyu
@router.message(Command("admin"))
@router.message(F.text == A_PANEL)
async def open_panel(message: Message, state: FSMContext, is_operator: bool = False) -> None:
    await state.clear()
    counts = await db.count_by_status()
    summary = (f"🆕 Yangi murojaatlar: <b>{counts.get('new', 0)}</b>\n"
               f"👀 Ko'rib chiqilmoqda: <b>{counts.get('reviewing', 0)}</b>\n"
               f"⚙️ Jarayonda: <b>{counts.get('in_progress', 0)}</b>\n\n")
    if is_operator:
        await message.answer("🛠 <b>Admin panel</b>\n\n" + summary + "Kerakli bo'limni tanlang 👇",
                             reply_markup=admin_menu())
        return
    ops_count = len(await db.operator_ids())
    await message.answer(
        "👑 <b>Bosh admin paneli</b>\n\n" + summary
        + f"📨 Murojaatlarni qabul qiluvchi adminlar: <b>{ops_count}</b> ta\n"
        + ("" if ops_count else "⚠️ Hozir murojaatlarni hech kim qabul qilmayapti, «👥 Adminlar» bo'limidan admin qo'shing.\n")
        + "\nKerakli bo'limni tanlang 👇",
        reply_markup=owner_menu(),
    )


@router.message(F.text == A_EXIT)
async def exit_panel(message: Message, state: FSMContext, lang: str) -> None:
    await state.clear()
    await message.answer(t(lang, "main_menu"), reply_markup=main_menu(lang, True))


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext, is_operator: bool = False) -> None:
    await state.clear()
    await message.answer("❌ Bekor qilindi.", reply_markup=admin_menu() if is_operator else owner_menu())


@router.callback_query(AdminCB.filter(F.action.in_({"cancel", "bc_cancel"})))
async def cb_cancel(cb: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await cb.message.edit_text("❌ Bekor qilindi.")
    await cb.answer()


# ================================================================ statistika
def _bar(part: int, total: int, width: int = 10) -> str:
    filled = round(width * part / total) if total else 0
    return "▰" * filled + "▱" * (width - filled)


@router.message(F.text == A_STATS)
async def stats(message: Message, state: FSMContext) -> None:
    await state.clear()
    s = await db.stats()
    total = s["total"] or 0
    lines = [
        "📊 <b>STATISTIKA</b>",
        f"<i>{now().strftime('%d.%m.%Y %H:%M')} holatiga</i>",
        SEP,
        f"👥 Foydalanuvchilar: <b>{s['users']}</b> (bugun +{s['users_today']})",
        f"📨 Jami murojaatlar: <b>{total}</b>",
        f"   📝 Shikoyatlar: <b>{s['by_type'].get('complaint', 0)}</b>",
        f"   💡 Takliflar: <b>{s['by_type'].get('suggestion', 0)}</b>",
        f"   🕶 Anonim: <b>{s['anonymous']}</b>",
        f"📅 Bugun: <b>{s['today']}</b> · 7 kun: <b>{s['week']}</b> · 30 kun: <b>{s['month']}</b>",
        SEP,
        "📊 <b>Holatlar bo'yicha:</b>",
    ]
    for st in STATUSES:
        c = s["by_status"].get(st, 0)
        lines.append(f"{t('uz', 'st_' + st)}: <b>{c}</b>\n<code>{_bar(c, total)}</code> {round(100 * c / total) if total else 0}%")
    lines += [SEP, "🗂 <b>Kategoriyalar bo'yicha:</b>"]
    if s["by_category"]:
        lines += [f"{t('uz', 'cat_' + cat)}: <b>{c}</b>" for cat, c in s["by_category"]]
    else:
        lines.append("—")
    resolved = s["by_status"].get("resolved", 0)
    closed = resolved + s["by_status"].get("rejected", 0)
    lines += [
        SEP,
        "📈 <b>Samaradorlik:</b>",
        f"✅ Hal qilinganlar ulushi: <b>{round(100 * resolved / total) if total else 0}%</b>",
        f"📂 Yopilganlar: <b>{closed}</b> · Ochiq: <b>{total - closed}</b>",
        f"📩 Yuborilgan javoblar: <b>{s['replies']}</b>",
        f"⏱ O'rtacha hal qilish vaqti: <b>{_hours(s['avg_hours'])}</b>",
        f"⭐ O'rtacha baho: <b>{s['avg_rating']:.1f}/5</b> ({s['rated']} ta baho)" if s["avg_rating"]
        else "⭐ O'rtacha baho: <b>—</b>",
        SEP,
        "🌐 <b>Tillar:</b> " + " · ".join(f"{LANG_NAMES[k]} {v}" for k, v in s["by_lang"].items() if k in LANG_NAMES),
    ]
    await message.answer("\n".join(lines))


def _hours(h: float | None) -> str:
    if h is None:
        return "—"
    if h < 1:
        return f"{round(h * 60)} daqiqa"
    if h < 48:
        return f"{h:.1f} soat"
    return f"{h / 24:.1f} kun"


# ================================================================ murojaatlar ro'yxati
async def _render_list(status: str, page: int) -> tuple[str, object]:
    st = None if status == "all" else status
    total = await db.count_appeals(st)
    pages = max(1, math.ceil(total / PAGE_SIZE))
    page = min(max(page, 0), pages - 1)
    items = await db.list_appeals(st, page * PAGE_SIZE, PAGE_SIZE)
    title = "📋 Barcha murojaatlar" if st is None else t("uz", f"st_{st}")
    text = f"<b>{title}</b>\nJami: <b>{total}</b> ta · Sahifa {page + 1}/{pages}"
    text += "\n\nKo'rish uchun murojaatni tanlang 👇" if items else "\n\n📭 Murojaatlar yo'q."
    return text, list_kb(items, status, page, pages)


@ops.message(F.text == A_NEW)
async def new_appeals(message: Message, state: FSMContext) -> None:
    await state.clear()
    text, kb = await _render_list("new", 0)
    await message.answer(text, reply_markup=kb)


@ops.message(F.text == A_ALL)
async def all_appeals(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("📂 <b>Murojaatlar</b>\n\nHolat bo'yicha filtrni tanlang:",
                         reply_markup=filters_kb(await db.count_by_status()))


@ops.callback_query(ListCB.filter())
async def list_cb(cb: CallbackQuery, callback_data: ListCB) -> None:
    if callback_data.status == "filters":
        text, kb = "📂 <b>Murojaatlar</b>\n\nHolat bo'yicha filtrni tanlang:", filters_kb(await db.count_by_status())
    else:
        text, kb = await _render_list(callback_data.status, callback_data.page)
    try:
        await cb.message.edit_text(text, reply_markup=kb)
    except TelegramAPIError:
        pass
    await cb.answer()


# ================================================================ murojaat kartochkasi
@ops.callback_query(AppealCB.filter(F.action == "view"))
async def view_appeal(cb: CallbackQuery, callback_data: AppealCB) -> None:
    data = await card_for(callback_data.id)
    if not data:
        await cb.answer("Murojaat topilmadi", show_alert=True)
        return
    await cb.message.answer(data[0], reply_markup=data[1])
    await cb.answer()


@ops.callback_query(AppealCB.filter(F.action == "st"))
async def change_status(cb: CallbackQuery, callback_data: AppealCB, bot: Bot) -> None:
    new = callback_data.value
    a = await db.get_appeal(callback_data.id)
    if not a or new not in STATUSES:
        await cb.answer("Murojaat topilmadi", show_alert=True)
        return
    if a["status"] == new:
        await cb.answer("Bu holat allaqachon o'rnatilgan")
        return

    await db.set_status(a["id"], new, cb.from_user.id)
    user = await db.get_user(a["user_id"])
    ulang = (user or {}).get("lang") or a["lang"] or "uz"
    delivered = True
    try:
        await bot.send_message(
            a["user_id"],
            t(ulang, "status_changed", id=a["id"], status=t(ulang, f"st_{new}"), hint=t(ulang, f"hint_{new}")),
        )
        if new == "resolved" and a["rating"] is None:
            await bot.send_message(a["user_id"], t(ulang, "ask_rating"), reply_markup=rating_kb(a["id"]))
    except TelegramAPIError:
        delivered = False

    await refresh_cards(bot, a["id"], cb.message)
    label = t("uz", f"st_{new}")
    if delivered:
        await cb.answer(f"Holat o'zgartirildi: {label}\nFoydalanuvchiga xabar yuborildi ✅")
    else:
        await cb.answer(f"Holat o'zgartirildi: {label}\n⚠️ Foydalanuvchi botni bloklagan, xabar yetkazilmadi.",
                        show_alert=True)


@ops.callback_query(AppealCB.filter(F.action == "reply"))
async def reply_start(cb: CallbackQuery, callback_data: AppealCB, state: FSMContext) -> None:
    if not await db.get_appeal(callback_data.id):
        await cb.answer("Murojaat topilmadi", show_alert=True)
        return
    await state.set_state(AdminForm.reply_text)
    await state.update_data(appeal_id=callback_data.id, card_chat=cb.message.chat.id, card_msg=cb.message.message_id)
    await cb.message.answer(
        f"✍️ <b>#{callback_data.id}</b> murojaatga javob matnini yuboring.\n\n"
        "<i>Javob foydalanuvchiga uning tilidagi rasmiy shablon bilan yetkaziladi.</i>",
        reply_markup=admin_cancel_kb(),
    )
    await cb.answer()


@ops.message(AdminForm.reply_text, F.text, NOT_MENU)
async def reply_send(message: Message, state: FSMContext, bot: Bot) -> None:
    data = await state.get_data()
    await state.clear()
    a = await db.get_appeal(data["appeal_id"])
    if not a:
        await message.answer("Murojaat topilmadi.")
        return
    text = message.text.strip()[:3500]
    user = await db.get_user(a["user_id"])
    ulang = (user or {}).get("lang") or a["lang"] or "uz"
    try:
        await bot.send_message(
            a["user_id"], t(ulang, "admin_reply", id=a["id"], text=escape(text), univ=escape(config.university)))
    except TelegramForbiddenError:
        await message.answer("⚠️ Javob yuborilmadi: foydalanuvchi botni bloklagan.")
        return
    except TelegramAPIError as e:
        await message.answer(f"⚠️ Javob yuborilmadi: {escape(str(e))}")
        return
    await db.add_reply(a["id"], message.from_user.id, text)
    await message.answer(f"✅ Javob <b>#{a['id']}</b> murojaat egasiga yuborildi.")
    await refresh_cards(bot, a["id"])
    # Javob yozilgan bo'lsa-yu holat hali "yangi" bo'lsa, eslatma
    if a["status"] == "new":
        await message.answer("💡 Eslatma: murojaat holati hali «🆕 Qabul qilindi». Kartochkadan holatni yangilashingiz mumkin.")


@ops.message(AdminForm.reply_text, NOT_MENU)
async def reply_wrong(message: Message) -> None:
    await message.answer("⚠️ Iltimos, javobni matn ko'rinishida yuboring yoki /cancel.")


@ops.callback_query(AppealCB.filter(F.action == "hist"))
async def history(cb: CallbackQuery, callback_data: AppealCB) -> None:
    a = await db.get_appeal(callback_data.id)
    if not a:
        await cb.answer("Murojaat topilmadi", show_alert=True)
        return
    lines = [f"📜 <b>#{a['id']} murojaat tarixi</b>", SEP, f"🕒 {dt(a['created_at'])} — 🆕 Murojaat yuborildi"]
    for log_ in await db.get_logs(a["id"]):
        who = escape(log_["admin_name"] or str(log_["admin_id"]))
        if log_["action"] == "status":
            lines.append(f"🕒 {dt(log_['created_at'])} — {who}: holat → {t('uz', 'st_' + log_['value'])}")
        else:
            snippet = escape(log_["value"][:150]) + ("…" if len(log_["value"]) > 150 else "")
            lines.append(f"🕒 {dt(log_['created_at'])} — {who}: ✍️ javob\n<blockquote>{snippet}</blockquote>")
    if a["rating"]:
        lines.append(f"⭐ Foydalanuvchi bahosi: {a['rating']}/5")
    text = "\n".join(lines)
    await cb.message.answer(text[:4000])
    await cb.answer()


@ops.callback_query(AppealCB.filter(F.action == "file"))
async def show_file(cb: CallbackQuery, callback_data: AppealCB, bot: Bot) -> None:
    a = await db.get_appeal(callback_data.id)
    if not a or not a["file_id"]:
        await cb.answer("Fayl topilmadi", show_alert=True)
        return
    await send_file(bot, cb.message.chat.id, a, reply_to=cb.message.message_id)
    await cb.answer()


# ================================================================ qidirish
@ops.message(F.text == A_SEARCH)
async def search_start(message: Message, state: FSMContext) -> None:
    await state.set_state(AdminForm.search_id)
    await message.answer("🔎 Murojaat raqamini (ID) yuboring, masalan: <code>12</code>", reply_markup=admin_cancel_kb())


@ops.message(AdminForm.search_id, F.text, NOT_MENU)
async def search_do(message: Message, state: FSMContext) -> None:
    raw = message.text.strip().lstrip("#")
    if not raw.isdigit():
        await message.answer("⚠️ Faqat raqam kiriting, masalan: <code>12</code>")
        return
    data = await card_for(int(raw))
    if not data:
        await message.answer(f"❌ #{raw} raqamli murojaat topilmadi. Boshqa raqam kiriting yoki /cancel.")
        return
    await state.clear()
    await message.answer(data[0], reply_markup=data[1])


# ================================================================ adminlar
async def _admins_view(viewer_id: int) -> tuple[str, object]:
    admins = await db.list_admins()
    lines = ["👥 <b>Adminlar ro'yxati</b>", SEP]
    for a in admins:
        name = escape(a["full_name"] or "—")
        uname = f" (@{escape(a['username'])})" if a["username"] else ""
        role = "👑 bosh admin — statistika va adminlar" if a["is_super"] else "📨 murojaatlarni qabul qiladi"
        lines.append(f"• {name}{uname}\n   {role}\n   🆔 <code>{a['user_id']}</code>")
    lines.append(SEP)
    if is_super(viewer_id):
        lines.append("Yangi murojaatlar faqat 📨 belgili adminlarga yuboriladi.\n"
                     "Admin qo'shish yoki o'chirish uchun tugmalardan foydalaning.")
    else:
        lines.append("ℹ️ Adminlarni faqat bosh admin boshqara oladi.")
    return "\n".join(lines), admins_kb(admins, is_super(viewer_id))


@router.message(F.text == A_ADMINS)
async def admins_list(message: Message, state: FSMContext) -> None:
    await state.clear()
    text, kb = await _admins_view(message.from_user.id)
    await message.answer(text, reply_markup=kb)


@router.callback_query(AdminCB.filter(F.action == "add"))
async def admin_add_start(cb: CallbackQuery, state: FSMContext) -> None:
    if not is_super(cb.from_user.id):
        await cb.answer("Faqat bosh admin uchun", show_alert=True)
        return
    await state.set_state(AdminForm.add_admin)
    await cb.message.answer(
        "➕ <b>Yangi admin qo'shish</b>\n\n"
        "Yangi adminning Telegram <b>ID raqamini</b> yuboring yoki uning biror xabarini shu yerga <b>forward</b> qiling.\n\n"
        "<i>ID ni @userinfobot orqali bilish mumkin. Yangi admin avval botga /start bosgan bo'lishi kerak.</i>",
        reply_markup=admin_cancel_kb(),
    )
    await cb.answer()


@router.message(AdminForm.add_admin, NOT_MENU)
async def admin_add_do(message: Message, state: FSMContext, bot: Bot) -> None:
    if not is_super(message.from_user.id):
        await state.clear()
        return
    new_id: int | None = None
    origin = message.forward_origin
    if origin is not None:
        sender = getattr(origin, "sender_user", None)
        if sender is None:
            await message.answer("⚠️ Bu foydalanuvchi forward sozlamalarini yopgan. Iltimos, ID raqamini yuboring.")
            return
        new_id = sender.id
    elif message.text and message.text.strip().isdigit():
        new_id = int(message.text.strip())
    if not new_id:
        await message.answer("⚠️ ID raqam yuboring yoki xabarni forward qiling. Bekor qilish: /cancel")
        return

    if not await db.add_admin(new_id, message.from_user.id):
        await message.answer("ℹ️ Bu foydalanuvchi allaqachon admin.")
        await state.clear()
        return
    await state.clear()
    user = await db.get_user(new_id)
    name = escape((user or {}).get("full_name") or str(new_id))
    await message.answer(f"✅ <b>{name}</b> (<code>{new_id}</code>) admin etib tayinlandi.")
    try:
        await bot.send_message(new_id, "🎉 Siz murojaatlar botida <b>admin</b> etib tayinlandingiz!\n\n"
                                       "Admin panelni ochish uchun /admin buyrug'ini yuboring.",
                               reply_markup=admin_menu())
    except TelegramAPIError:
        await message.answer("⚠️ Yangi adminga xabar yuborilmadi — u hali botni ishga tushirmagan. "
                             "Unga botga /start bosishini ayting.")
    text, kb = await _admins_view(message.from_user.id)
    await message.answer(text, reply_markup=kb)


@router.callback_query(AdminCB.filter(F.action == "del"))
async def admin_delete(cb: CallbackQuery, callback_data: AdminCB, bot: Bot) -> None:
    if not is_super(cb.from_user.id):
        await cb.answer("Faqat bosh admin uchun", show_alert=True)
        return
    if is_super(callback_data.id):
        await cb.answer("Bosh adminni o'chirib bo'lmaydi", show_alert=True)
        return
    await db.remove_admin(callback_data.id)
    await cb.answer("🗑 Admin o'chirildi")
    try:
        user = await db.get_user(callback_data.id)
        await bot.send_message(callback_data.id, "ℹ️ Sizning admin huquqingiz bekor qilindi.",
                               reply_markup=main_menu((user or {}).get("lang") or "uz"))
    except TelegramAPIError:
        pass
    text, kb = await _admins_view(cb.from_user.id)
    await cb.message.edit_text(text, reply_markup=kb)


# ================================================================ xabar tarqatish
@ops.message(F.text == A_BROADCAST)
async def broadcast_start(message: Message, state: FSMContext) -> None:
    await state.set_state(AdminForm.broadcast)
    await message.answer(
        "📢 <b>Xabar tarqatish</b>\n\nBarcha foydalanuvchilarga yuboriladigan xabarni jo'nating "
        "(matn, rasm, video, hujjat — istalgan format).",
        reply_markup=admin_cancel_kb(),
    )


@ops.message(AdminForm.broadcast, NOT_MENU)
async def broadcast_preview(message: Message, state: FSMContext) -> None:
    users = await db.all_user_ids()
    await state.update_data(bc_chat=message.chat.id, bc_msg=message.message_id)
    await state.set_state(AdminForm.broadcast_confirm)
    await message.answer(f"Yuqoridagi xabar <b>{len(users)}</b> ta foydalanuvchiga yuborilsinmi?",
                         reply_markup=broadcast_confirm_kb(len(users)))


@ops.callback_query(AdminForm.broadcast_confirm, AdminCB.filter(F.action == "bc_send"))
async def broadcast_send(cb: CallbackQuery, state: FSMContext, bot: Bot) -> None:
    data = await state.get_data()
    await state.clear()
    users = await db.all_user_ids()
    await cb.message.edit_text(f"⏳ Yuborilmoqda... (0/{len(users)})")
    await cb.answer()
    ok = fail = 0
    for i, uid in enumerate(users, 1):
        try:
            await bot.copy_message(uid, data["bc_chat"], data["bc_msg"])
            ok += 1
        except TelegramRetryAfter as e:
            await asyncio.sleep(e.retry_after)
            try:
                await bot.copy_message(uid, data["bc_chat"], data["bc_msg"])
                ok += 1
            except TelegramAPIError:
                fail += 1
        except TelegramAPIError:
            fail += 1
        if i % 25 == 0:
            try:
                await cb.message.edit_text(f"⏳ Yuborilmoqda... ({i}/{len(users)})")
            except TelegramAPIError:
                pass
        await asyncio.sleep(0.05)
    await cb.message.edit_text(f"📢 <b>Xabar tarqatish yakunlandi</b>\n\n✅ Yetkazildi: <b>{ok}</b>\n❌ Yetkazilmadi: <b>{fail}</b>")


# ================================================================ Excel eksport (filtrlar bilan)
FILTER_OPTIONS: dict[str, list[tuple[str, str]]] = {
    "type": list(xl.TYPE_LABELS.items()),
    "status": [("all", "Hammasi")] + [(s, t("uz", f"st_{s}")) for s in STATUSES],
    "cat": [("all", "Hammasi")] + [(c, t("uz", f"cat_{c}")) for c in CATEGORIES],
    "period": list(xl.PERIOD_LABELS.items()),
    "anon": list(xl.ANON_LABELS.items()),
}
FILTER_TITLES = {"type": "📌 Turi", "status": "📊 Holat", "cat": "🗂 Kategoriya",
                 "period": "📅 Davr", "anon": "🕶 Yuboruvchi"}


def _filter_value_label(f: dict, key: str) -> str:
    if key == "period":
        return xl.period_label(f)
    return dict(FILTER_OPTIONS[key]).get(f[key], "Hammasi")


async def _get_filter(state: FSMContext) -> dict:
    data = await state.get_data()
    return {**xl.DEFAULT_FILTER, **data.get("exf", {})}


async def _export_panel(f: dict) -> tuple[str, InlineKeyboardMarkup]:
    count = await db.count_filtered(xl.resolve_period(f))
    lines = ["📤 <b>Excel eksport</b>", "Filtrlarni sozlang va «Yuklab olish» tugmasini bosing.", SEP]
    lines += [f"{FILTER_TITLES[k]}: <b>{escape(_filter_value_label(f, k))}</b>" for k in FILTER_TITLES]
    lines += [SEP, f"🔢 Filtrga mos murojaatlar: <b>{count}</b> ta",
              "", "<i>Faylda: umumiy statistika va diagrammalar, barcha murojaatlar, "
              "shikoyatlar va takliflar alohida varaqda, javoblar tarixi.</i>"]
    rows = [[InlineKeyboardButton(text=f"{FILTER_TITLES[k]} ›", callback_data=ExportCB(action="open", f=k).pack())]
            for k in FILTER_TITLES]
    rows.append([
        InlineKeyboardButton(text=f"📥 Yuklab olish ({count})", callback_data=ExportCB(action="dl").pack()),
        InlineKeyboardButton(text="♻️ Tozalash", callback_data=ExportCB(action="reset").pack()),
    ])
    return "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=rows)


def _options_kb(f: dict, key: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for value, label in FILTER_OPTIONS[key]:
        mark = "✅ " if f[key] == value else ""
        b.button(text=f"{mark}{label}", callback_data=ExportCB(action="set", f=key, v=value))
    if key == "period":
        mark = "✅ " if f["period"] == "custom" else ""
        b.button(text=f"{mark}🗓 Boshqa sana oralig'i…", callback_data=ExportCB(action="custom"))
    b.button(text="🔙 Orqaga", callback_data=ExportCB(action="menu"))
    b.adjust(2)
    return b.as_markup()


@ops.message(F.text == A_EXPORT)
async def export_start(message: Message, state: FSMContext) -> None:
    f = await _get_filter(state)
    await state.set_state(None)
    text, kb = await _export_panel(f)
    await message.answer(text, reply_markup=kb)


@ops.callback_query(ExportCB.filter())
async def export_cb(cb: CallbackQuery, callback_data: ExportCB, state: FSMContext) -> None:
    f = await _get_filter(state)
    action = callback_data.action

    if action == "open" and callback_data.f in FILTER_OPTIONS:
        await cb.message.edit_text(f"{FILTER_TITLES[callback_data.f]} — tanlang:",
                                   reply_markup=_options_kb(f, callback_data.f))
        await cb.answer()
        return
    if action == "custom":
        await state.set_state(AdminForm.export_range)
        await cb.message.answer(
            "🗓 Sana oralig'ini yuboring:\n<code>01.11.2026-30.11.2026</code>\n\n"
            "Bitta kun uchun bitta sana yetarli: <code>15.11.2026</code>",
            reply_markup=admin_cancel_kb())
        await cb.answer()
        return
    if action == "dl":
        await cb.answer("⏳ Fayl tayyorlanmoqda...")
        await _send_export(cb.message, f)
        return

    if action == "set" and callback_data.f in FILTER_OPTIONS:
        if callback_data.v in dict(FILTER_OPTIONS[callback_data.f]):
            f[callback_data.f] = callback_data.v
    elif action == "reset":
        f = dict(xl.DEFAULT_FILTER)
    await state.update_data(exf=f)
    text, kb = await _export_panel(f)
    try:
        await cb.message.edit_text(text, reply_markup=kb)
    except TelegramAPIError:
        pass
    await cb.answer()


def _parse_date(s: str) -> datetime | None:
    for pattern in ("%d.%m.%Y", "%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(s.strip(), pattern)
        except ValueError:
            continue
    return None


@ops.message(AdminForm.export_range, F.text, NOT_MENU)
async def export_range(message: Message, state: FSMContext) -> None:
    parts = re.findall(r"\d{1,4}[./-]\d{1,2}[./-]\d{1,4}", message.text)
    dates = [_parse_date(p) for p in parts[:2]]
    if not dates or any(d is None for d in dates):
        await message.answer("⚠️ Format noto'g'ri. Masalan: <code>01.11.2026-30.11.2026</code>")
        return
    start, end = dates[0], dates[-1]
    if end < start:
        start, end = end, start
    f = await _get_filter(state)
    f.update(period="custom", custom_from=start.strftime("%d.%m.%Y"), custom_to=end.strftime("%d.%m.%Y"))
    await state.set_state(None)
    await state.update_data(exf=f)
    text, kb = await _export_panel(f)
    await message.answer(text, reply_markup=kb)


async def _send_export(message: Message, f: dict) -> None:
    rf = xl.resolve_period(f)
    appeals = await db.query_filtered(rf)
    if not appeals:
        await message.answer("📭 Tanlangan filtr bo'yicha murojaatlar topilmadi.")
        return
    logs = await db.logs_for([a["id"] for a in appeals])
    data = await asyncio.to_thread(xl.build_workbook, appeals, logs, f)
    parts = ["murojaatlar"]
    if f["type"] != "all":
        parts.append("shikoyatlar" if f["type"] == "complaint" else "takliflar")
    if f["status"] != "all":
        parts.append(f["status"])
    if f["cat"] != "all":
        parts.append(f["cat"])
    parts.append(now().strftime("%Y%m%d_%H%M"))
    caption = (f"📤 <b>Excel hisobot</b>\n\n🔢 Murojaatlar: <b>{len(appeals)}</b> ta\n"
               f"🔎 {escape(xl.describe(f))}")
    await message.answer_document(BufferedInputFile(data, filename="_".join(parts) + ".xlsx"), caption=caption[:1024])
