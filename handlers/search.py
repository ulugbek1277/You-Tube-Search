from aiogram import types, Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from services.youtube_api import search_youtube_videos
from utils.formatter import format_video_results
from utils.user_data import add_search, get_user_history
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

@router.callback_query(F.data == "menu_search")
async def menu_search(call: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    texts = {
        "uz": "Qidiruv uchun ism-familiya kiriting:",
        "ru": "Введите имя и фамилию для поиска:",
        "en": "Enter full name to search:"
    }
    await call.message.answer(texts.get(lang))
    await state.set_state(LangStates.waiting_for_search)
    await call.answer()

@router.message(LangStates.waiting_for_search)
async def handle_search(message: types.Message, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    query = message.text.strip()

    if not query:
        texts = {
            "uz": "Iltimos, qidiruv uchun ism kiriting.",
            "ru": "Пожалуйста, введите имя для поиска.",
            "en": "Please enter a name to search."
        }
        await message.answer(texts.get(lang))
        return

    results = await search_youtube_videos(query)

    if not results:
        texts = {
            "uz": "❌ Hech qanday video topilmadi.\nBot faqat mashhur insonlarning videolarini topadi.",
            "ru": "❌ Видео не найдено.\nБот ищет только видео известных людей.",
            "en": "❌ No videos found.\nThe bot searches videos of famous people only."
        }
        await message.answer(texts.get(lang))
    else:
        add_search(message.from_user.id, query)  # Tarixga qo'shish
        text, keyboard = format_video_results(results)
        await message.answer(text, reply_markup=keyboard, disable_web_page_preview=True)

    await state.clear()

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
    data = await state.get_data()
    lang = data.get("lang", "uz")
    texts = {
        "uz": "Savolingizni yozing, adminga yuboriladi.",
        "ru": "Напишите ваш вопрос, он будет отправлен администратору.",
        "en": "Write your question, it will be sent to the admin."
    }
    await call.message.answer(texts.get(lang))
    await state.set_state(LangStates.waiting_for_admin_question)
    await call.answer()

@router.message(LangStates.waiting_for_admin_question)
async def handle_admin_question(message: types.Message, state: FSMContext):
    await message.bot.send_message(ADMIN_ID, f"User @{message.from_user.username} (ID: {message.from_user.id}) savol yubordi:\n\n{message.text}")
    texts = {
        "uz": "Savolingiz adminga yuborildi, tez orada javob olasiz.",
        "ru": "Ваш вопрос отправлен администратору, скоро получите ответ.",
        "en": "Your question has been sent to the admin, you will get a response soon."
    }
    data = await state.get_data()
    lang = data.get("lang", "uz")
    await message.answer(texts.get(lang))
    await state.clear()

@router.callback_query(F.data == "search_again")
async def search_again(call: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    lang = data.get("lang", "uz")
    texts = {
        "uz": "Yana qidiruv uchun ism kiriting:",
        "ru": "Введите имя для нового поиска:",
        "en": "Enter name for new search:"
    }
    await call.message.answer(texts.get(lang))
    await state.set_state(LangStates.waiting_for_search)
    await call.answer()