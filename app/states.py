from aiogram.fsm.state import State, StatesGroup


class AppealForm(StatesGroup):
    category = State()
    anonymous = State()
    full_name = State()
    phone = State()
    faculty = State()
    text = State()
    confirm = State()


class AdminForm(StatesGroup):
    reply_text = State()
    search_id = State()
    add_admin = State()
    broadcast = State()
    broadcast_confirm = State()
    export_range = State()
