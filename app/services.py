"""Matnlarni shakllantirish va adminlarga xabar yuborish."""
import logging
from html import escape

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError, TelegramBadRequest
from aiogram.types import Message

from app import db
from app.keyboards import appeal_admin_kb
from app.texts import LANG_NAMES, t

log = logging.getLogger(__name__)
SEP = "━━━━━━━━━━━━━━━━━━"


def dt(value: str | None) -> str:
    return value[:16] if value else "—"


def admin_card(a: dict, replies: int = 0) -> str:
    title = "🆕 <b>YANGI MUROJAAT</b>" if a["status"] == "new" else "📄 <b>MUROJAAT</b>"
    lines = [
        f"{title} <b>#{a['id']}</b>",
        SEP,
        f"📌 <b>Turi:</b> {t('uz', 'type_' + a['type'])}",
        f"🗂 <b>Kategoriya:</b> {t('uz', 'cat_' + a['category'])}",
        f"📊 <b>Holati:</b> {t('uz', 'st_' + a['status'])}",
        SEP,
    ]
    if a["is_anonymous"]:
        lines.append("👤 <b>Yuboruvchi:</b> 🕶 Anonim")
    else:
        tg = escape(a["tg_name"] or "—")
        if a["tg_username"]:
            tg += f" (@{escape(a['tg_username'])})"
        lines += [
            f"👤 <b>F.I.Sh:</b> {escape(a['full_name'] or '—')}",
            f"📞 <b>Telefon:</b> {escape(a['phone'] or '—')}",
            f"🎓 <b>Fakultet/guruh:</b> {escape(a['faculty'] or '—')}",
            f"💬 <b>Telegram:</b> <a href=\"tg://user?id={a['user_id']}\">{tg}</a>",
            f"🆔 <b>User ID:</b> <code>{a['user_id']}</code>",
        ]
    lines.append(f"🌐 <b>Til:</b> {LANG_NAMES.get(a['lang'], a['lang'] or '—')}")
    lines.append(f"🕒 <b>Yuborilgan:</b> {dt(a['created_at'])}")
    if a["updated_at"] != a["created_at"]:
        lines.append(f"🔄 <b>Yangilangan:</b> {dt(a['updated_at'])}")
    if a["file_id"]:
        lines.append("📎 <b>Fayl:</b> biriktirilgan")
    if replies:
        lines.append(f"📩 <b>Javoblar:</b> {replies} ta")
    if a["rating"]:
        lines.append(f"⭐ <b>Baho:</b> {a['rating']}/5")
    lines += [SEP, "💬 <b>Matn:</b>", f"<blockquote expandable>{escape(a['text'])}</blockquote>"]
    return "\n".join(lines)


async def card_for(appeal_id: int) -> tuple[str, object] | None:
    a = await db.get_appeal(appeal_id)
    if not a:
        return None
    replies = len(await db.get_logs(appeal_id, "reply"))
    return admin_card(a, replies), appeal_admin_kb(a)


def user_detail(a: dict, replies: list[dict], lang: str) -> str:
    rep = ""
    if replies:
        rep = t(lang, "replies_header")
        for r in replies:
            rep += f"\n\n🕒 <i>{dt(r['created_at'])}</i>\n<blockquote>{escape(r['value'])}</blockquote>"
    text = t(
        lang, "my_detail",
        id=a["id"], type=t(lang, "type_" + a["type"]), category=t(lang, "cat_" + a["category"]),
        status=t(lang, "st_" + a["status"]), date=dt(a["created_at"]),
        rating=t(lang, "your_rating", r=a["rating"]) if a["rating"] else "",
        text=escape(a["text"]), replies=rep,
    )
    return text[:4000]


async def send_file(bot: Bot, chat_id: int, a: dict, reply_to: int | None = None) -> None:
    kwargs = {"caption": f"📎 Murojaat #{a['id']} fayli", "reply_to_message_id": reply_to}
    sender = {
        "photo": bot.send_photo, "video": bot.send_video, "document": bot.send_document,
    }.get(a["file_type"])
    if sender:
        await sender(chat_id, a["file_id"], **kwargs)


async def notify_admins(bot: Bot, appeal_id: int) -> None:
    a = await db.get_appeal(appeal_id)
    text, kb = admin_card(a), appeal_admin_kb(a)
    recipients = await db.operator_ids()
    if not recipients:
        log.warning("Murojaat #%s: qabul qiluvchi admin yo'q (Adminlar bo'limidan admin qo'shing)", appeal_id)
    for admin_id in recipients:
        try:
            msg = await bot.send_message(admin_id, text, reply_markup=kb)
            await db.save_notif(appeal_id, admin_id, msg.message_id)
            if a["file_id"]:
                await send_file(bot, admin_id, a, reply_to=msg.message_id)
        except TelegramAPIError as e:
            log.warning("Admin %s ga xabar yuborilmadi: %s", admin_id, e)


async def refresh_cards(bot: Bot, appeal_id: int, extra: Message | None = None) -> None:
    """Barcha adminlardagi murojaat kartochkasini yangilaydi."""
    data = await card_for(appeal_id)
    if not data:
        return
    text, kb = data
    targets = {(n["chat_id"], n["message_id"]) for n in await db.get_notifs(appeal_id)}
    if extra:
        targets.add((extra.chat.id, extra.message_id))
    for chat_id, message_id in targets:
        try:
            await bot.edit_message_text(text=text, chat_id=chat_id, message_id=message_id, reply_markup=kb)
        except TelegramBadRequest as e:
            if "not modified" not in str(e):
                log.debug("Kartochka yangilanmadi %s/%s: %s", chat_id, message_id, e)
        except TelegramAPIError as e:
            log.debug("Kartochka yangilanmadi %s/%s: %s", chat_id, message_id, e)
