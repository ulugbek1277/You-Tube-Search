from aiogram import types, Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from utils.user_data import get_user_history
import os

router = Router()

ADMIN_ID = int(os.getenv("ADMIN_ID", 0))

class LangStates(StatesGroup):
    waiting_for_lang = State()
    waiting_for_search = State()
    waiting_for_admin_question = State()

LANGUAGES = {
    "uz": "🇺🇿 O‘zbekcha",
    "ru": "🇷🇺 Русский",
    "en": "🇬🇧 English"
}

@router.message(F.text == "/start")
async def start(message: types.Message, state: FSMContext):
    kb = types.InlineKeyboardMarkup(row_width=3)
    for code, lang_name in LANGUAGES.items():
        kb.insert(types.InlineKeyboardButton(text=lang_name, callback_data=f"lang:{code}"))
    await message.answer("Tilni tanlang / Choose language / Выберите язык:", reply_markup=kb)
    await state.set_state(LangStates.waiting_for_lang)

@router.callback_query(F.data.startswith("lang:"))
async def set_language(call: types.CallbackQuery, state: FSMContext):
    lang_code = call.data.split(":")[1]
    await state.update_data(lang=lang_code)
    await call.message.edit_text(f"Til {LANGUAGES.get(lang_code)} tanlandi.")
    
    kb = types.InlineKeyboardMarkup(row_width=2)
    texts = {
        "uz": ["Qidiruv", "Tarix", "Admin"],
        "ru": ["Поиск", "История", "Админ"],
        "en": ["Search", "History", "Admin"]
    }
    buttons = texts.get(lang_code, texts["uz"])
    kb.add(types.InlineKeyboardButton(buttons[0], callback_data="menu_search"))
    kb.add(types.InlineKeyboardButton(buttons[1], callback_data="menu_history"))
    kb.add(types.InlineKeyboardButton(buttons[2], callback_data="menu_admin"))

    await call.message.answer("Asosiy menyu:", reply_markup=kb)
    await call.answer()

@router.callback_query(F.data == "menu_history")
async def menu_history(call: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    history = get_user_history(call.from_user.id)

    if not history:
        texts = {
            "uz": "Sizda tarix mavjud emas.",
            "ru": "У вас нет истории.",
            "en": "You have no history."
        }
        await call.message.answer(texts.get(lang))
    else:
        text = "📜 Qidiruv tarixingiz:\n\n" + "\n".join(f"- {item}" for item in history)
        await call.message.answer(text)
    await call.answer()

@router.callback_query(F.data == "menu_admin")
async def menu_admin(call: types.CallbackQuery, state: FSMContext):
    data = await state.get_data_