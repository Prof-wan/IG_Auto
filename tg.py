"""Tiny Telegram helper (no extra libraries)."""
import json, os, requests

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

def call(method, files=None, **params):
    r = requests.post(f"https://api.telegram.org/bot{TOKEN}/{method}",
                      data=params, files=files, timeout=60)
    data = r.json()
    if not data.get("ok"):
        raise RuntimeError(f"Telegram {method} failed: {data}")
    return data["result"]

def send_text(text):
    return call("sendMessage", chat_id=CHAT_ID, text=text)

def send_draft(photo_path, caption, date):
    keyboard = {"inline_keyboard": [[
        {"text": "✅ Approve", "callback_data": f"approve:{date}"},
        {"text": "❌ Reject",  "callback_data": f"reject:{date}"},
    ]]}
    with open(photo_path, "rb") as f:
        return call("sendPhoto", files={"photo": f}, chat_id=CHAT_ID,
                    caption=(f"Draft for {date}\n\n{caption}")[:1024],
                    reply_markup=json.dumps(keyboard))
