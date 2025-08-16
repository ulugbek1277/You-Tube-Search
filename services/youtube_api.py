import os
import aiohttp
from dotenv import load_dotenv
from cachetools import TTLCache, cached

load_dotenv()

API_KEY = os.getenv("YOUTUBE_API_KEY")
YOUTUBE_SEARCH_URL = "https://www.googleapis.com/youtube/v3/search"

cache = TTLCache(maxsize=100, ttl=300)

@cached(cache)
async def search_youtube_videos(query: str, max_results: int = 5):
    params = {
        "part": "snippet",
        "q": query,
        "key": API_KEY,
        "type": "video",
        "maxResults": max_results,
        "safeSearch": "strict"
    }

    async with aiohttp.ClientSession() as session:
        async with session.get(YOUTUBE_SEARCH_URL, params=params) as resp:
            if resp.status != 200:
                return []
            data = await resp.json()
            return data.get("items", [])