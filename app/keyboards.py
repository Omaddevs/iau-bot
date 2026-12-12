from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.texts import CATEGORIES, LANG_NAMES, LANGS, STATUSES, t


# ---------------------------------------------------------------- callback data
class LangCB(CallbackData, prefix="lang"):
    code: str


class CatCB(CallbackData, prefix="cat"):
    key: str


class AnonCB(CallbackData, prefix="anon"):
    value: int


class ConfirmCB(CallbackData, prefix="cf"):
    action: str  # send | cancel


class MyCB(CallbackData, prefix="my"):
    id: int  # 0 = ro'yxatga qaytish


class RateCB(CallbackData, prefix="rate"):
    id: int
    score: int


class AppealCB(CallbackData, prefix="ap"):
    action: str  # view | st | reply | hist | file
    id: int
    value: str = ""


class ListCB(CallbackData, prefix="ls"):
    status: str  # filters | all | <status>
    page: int = 0


class ExportCB(CallbackData, prefix="ex"):
    action: str  # menu | open | set | custom | dl | reset
    f: str = ""  # type | status | cat | period | anon
    v: str = ""


class AdminCB(CallbackData, prefix="adm"):
    action: str  # add | del | cancel | bc_send | bc_cancel
    id: int = 0


# ---------------------------------------------------------------- admin button texts
A_PANEL = "🛠 Admin panel"
A_STATS = "📊 Statistika"
A_NEW = "📥 Yangi murojaatlar"
A_ALL = "📂 Barcha murojaatlar"
A_SEARCH = "🔎 ID bo'yicha qidirish"
A_ADMINS = "👥 Adminlar"
A_BROADCAST = "📢 Xabar yuborish"
A_EXPORT = "📤 Excel eksport"
A_EXIT = "🏠 Foydalanuvchi menyusi"


# ---------------------------------------------------------------- user keyboards
def lang_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=LANG_NAMES[code], callback_data=LangCB(code=code).pack())] for code in LANGS
    ])


def main_menu(lang: str, is_admin: bool = False) -> ReplyKeyboardMarkup:
    rows = [
        [KeyboardButton(text=t(lang, "btn_complaint")), KeyboardButton(text=t(lang, "btn_suggestion"))],
        [KeyboardButton(text=t(lang, "btn_my"))],
        [KeyboardButton(text=t(lang, "btn_lang")), KeyboardButton(text=t(lang, "btn_info"))],
    ]
    if is_admin:
        rows.append([KeyboardButton(text=A_PANEL)])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)


def cancel_kb(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text=t(lang, "btn_cancel"))]], resize_keyboard=True)


def phone_kb(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text=t(lang, "btn_phone"), request_contact=True)],
        [KeyboardButton(text=t(lang, "btn_cancel"))],
    ], resize_keyboard=True)


def categories_kb(lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for key in CATEGORIES:
        b.button(text=t(lang, f"cat_{key}"), callback_data=CatCB(key=key))
    b.adjust(2)
    return b.as_markup()


def anon_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(lang, "btn_anon_no"), callback_data=AnonCB(value=0).pack())],
        [InlineKeyboardButton(text=t(lang, "btn_anon_yes"), callback_data=AnonCB(value=1).pack())],
    ])


def confirm_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=t(lang, "btn_send"), callback_data=ConfirmCB(action="send").pack()),
        InlineKeyboardButton(text=t(lang, "btn_cancel"), callback_data=ConfirmCB(action="cancel").pack()),
    ]])


def my_list_kb(appeals: list[dict], lang: str) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for a in appeals:
        icon = "📝" if a["type"] == "complaint" else "💡"
        b.button(text=f"#{a['id']} {icon} · {t(lang, 'st_' + a['status'])} · {a['created_at'][:10]}",
                 callback_data=MyCB(id=a["id"]))
    b.adjust(1)
    return b.as_markup()


def my_detail_kb(appeal: dict, lang: str) -> InlineKeyboardMarkup:
    rows = []
    if appeal["status"] == "resolved" and appeal["rating"] is None:
        rows.append([InlineKeyboardButton(text=f"{s}⭐", callback_data=RateCB(id=appeal["id"], score=s).pack())
                     for s in range(1, 6)])
    rows.append([InlineKeyboardButton(text=t(lang, "btn_back"), callback_data=MyCB(id=0).pack())])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def rating_kb(appeal_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=f"{s}⭐", callback_data=RateCB(id=appeal_id, score=s).pack()) for s in range(1, 6)
    ]])


# ---------------------------------------------------------------- admin keyboards
def admin_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text=A_NEW), KeyboardButton(text=A_ALL)],
        [KeyboardButton(text=A_STATS), KeyboardButton(text=A_SEARCH)],
        [KeyboardButton(text=A_ADMINS), KeyboardButton(text=A_BROADCAST)],
        [KeyboardButton(text=A_EXPORT)],
        [KeyboardButton(text=A_EXIT)],
    ], resize_keyboard=True)


def owner_menu() -> ReplyKeyboardMarkup:
    """Bosh admin menyusi: faqat statistika va adminlar."""
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text=A_STATS), KeyboardButton(text=A_ADMINS)],
        [KeyboardButton(text=A_EXIT)],
    ], resize_keyboard=True)


def appeal_admin_kb(appeal: dict) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for st in STATUSES[1:]:
        label = t("uz", f"st_{st}")
        if appeal["status"] == st:
            label = f"• {label} •"
        b.button(text=label, callback_data=AppealCB(action="st", id=appeal["id"], value=st))
    b.button(text="✍️ Javob yozish", callback_data=AppealCB(action="reply", id=appeal["id"]))
    b.button(text="📜 Tarix", callback_data=AppealCB(action="hist", id=appeal["id"]))
    sizes = [2, 2, 2]
    if appeal.get("file_id"):
        b.button(text="📎 Faylni ko'rish", callback_data=AppealCB(action="file", id=appeal["id"]))
        sizes.append(1)
    b.adjust(*sizes)
    return b.as_markup()


def filters_kb(counts: dict[str, int]) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for st in STATUSES:
        b.button(text=f"{t('uz', 'st_' + st)} ({counts.get(st, 0)})", callback_data=ListCB(status=st))
    b.button(text=f"📋 Hammasi ({sum(counts.values())})", callback_data=ListCB(status="all"))
    b.adjust(2, 2, 1, 1)
    return b.as_markup()


def list_kb(items: list[dict], status: str, page: int, pages: int) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for a in items:
        icon = "📝" if a["type"] == "complaint" else "💡"
        st_icon = t("uz", "st_" + a["status"]).split()[0]
        cat = t("uz", "cat_" + a["category"])
        b.button(text=f"#{a['id']} {icon} {cat} · {st_icon} · {a['created_at'][5:16]}",
                 callback_data=AppealCB(action="view", id=a["id"]))
    b.adjust(1)
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=ListCB(status=status, page=page - 1).pack()))
    nav.append(InlineKeyboardButton(text=f"{page + 1}/{pages}", callback_data=ListCB(status=status, page=page).pack()))
    if page < pages - 1:
        nav.append(InlineKeyboardButton(text="▶️", callback_data=ListCB(status=status, page=page + 1).pack()))
    b.row(*nav)
    b.row(InlineKeyboardButton(text="🔙 Filtrlar", callback_data=ListCB(status="filters").pack()))
    return b.as_markup()


def admins_kb(admins: list[dict], can_manage: bool) -> InlineKeyboardMarkup | None:
    if not can_manage:
        return None
    b = InlineKeyboardBuilder()
    b.button(text="➕ Admin qo'shish", callback_data=AdminCB(action="add"))
    for a in admins:
        if not a["is_super"]:
            name = a["full_name"] or str(a["user_id"])
            b.button(text=f"🗑 {name}", callback_data=AdminCB(action="del", id=a["user_id"]))
    b.adjust(1)
    return b.as_markup()


def admin_cancel_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="❌ Bekor qilish", callback_data=AdminCB(action="cancel").pack())
    ]])


def broadcast_confirm_kb(count: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=f"✅ Yuborish ({count} ta)", callback_data=AdminCB(action="bc_send").pack()),
        InlineKeyboardButton(text="❌ Bekor qilish", callback_data=AdminCB(action="bc_cancel").pack()),
    ]])
