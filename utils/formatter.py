from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def format_video_results(items):
    text = "🎬 Topilgan videolar:\n\n"
    kb = InlineKeyboardMarkup(row_width=1)

    for i, item in enumerate(items, 1):
        title = item["snippet"]["title"]
        video_id = item["id"]["videoId"]
        url = f"https://youtu.be/{video_id}"
        desc = item["snippet"].get("description", "")
        desc_short = desc[:100] + "..." if desc else "Tavsifi mavjud emas."

        text += f"{i}. 🎥 {title}\n   {desc_short}\n"
        kb.add(InlineKeyboardButton(text=f"▶️ Video {i}", url=url))

    kb.add(InlineKeyboardButton(text="🔁 Yana qidirish", callback_data="search_again"))

    return text, kb