import os
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.utils.keyboard import ReplyKeyboardMarkup, KeyboardButton
from dotenv import load_dotenv
import aiohttp

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

async def search_youtube(query: str):
    url = "https://www.googleapis.com/youtube/v3/search"
    params = {
        "part": "snippet",
        "q": query,
        "type": "video",
        "maxResults": 3,
        "key": YOUTUBE_API_KEY
    }
    async with aiohttp.ClientSession() as session:
        async with session.get(url, params=params) as resp:
            data = await resp.json()
            return data.get("items", [])

@dp.message(Command(commands=["start"]))
async def start_command(message: Message):
    await message.answer("Salom! Men YouTube mashhur insonlar haqida ma'lumot topuvchi botman.\nIsm-familiya kiriting:")

@dp.message()
async def handle_message(message: Message):
    query = message.text.strip()
    results = await search_youtube(query)
    if not results:
        await message.answer("Kechirasiz, hech qanday video topilmadi.")
        return

    response = ""
    for i, item in enumerate(results, start=1):
        title = item["snippet"]["title"]
        video_id = item["id"]["videoId"]
        url = f"https://youtu.be/{video_id}"
        description = item["snippet"].get("description", "")
        response += f"{i}. 🎥 {title} — [Video]({url})\n{description[:200]}...\n\n"

    await message.answer(response, parse_mode="Markdown")

if __name__ == "__main__":
    import asyncio
    asyncio.run(dp.start_polling(bot))
