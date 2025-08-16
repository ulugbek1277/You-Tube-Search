import json
import os

DATA_FILE = "user_history.json"

def load_history():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_history(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def add_search(user_id: int, name: str):
    data = load_history()
    user_str = str(user_id)
    if user_str not in data:
        data[user_str] = []
    if name not in data[user_str]:
        data[user_str].append(name)
    save_history(data)

def get_user_history(user_id: int):
    data = load_history()
    return data.get(str(user_id), [])