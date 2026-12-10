
import os
import requests
from flask import Flask, request

TOKEN = os.environ["BOT_TOKEN"]
BASE_URL = f"https://api.telegram.org/bot{TOKEN}"
PUBLIC_URL = os.environ.get("RENDER_EXTERNAL_URL", "").rstrip("/")

app = Flask(__name__)

def send_message(chat_id, text, keyboard=None):
    data = {"chat_id": chat_id, "text": text}
    if keyboard:
        data["reply_markup"] = keyboard

    requests.post(
        f"{BASE_URL}/sendMessage",
        json=data,
        timeout=20
    )

def menu():
    return {
        "inline_keyboard": [
            [{"text": "🔔 Повітряна тривога", "callback_data": "alert"}],
            [{"text": "💡 Графіки відключень", "callback_data": "light"}],
            [{"text": "📡 Рівненщина", "callback_data": "region"}],
            [{"text": "📢 Повідомити інформацію", "callback_data": "report"}],
            [{"text": "📣 Наш канал", "url": "https://t.me/control_rv"}]
        ]
    }

@app.route("/", methods=["GET"])
def home():
    return "Control_RV Monitoring Bot is running!"

@app.route("/webhook", methods=["POST"])
def webhook():
    update = request.get_json(silent=True) or {}

    if "message" in update:
        msg = update["message"]
        chat_id = msg["chat"]["id"]

        if msg.get("text") == "/start":
            send_message(
                chat_id,
                "Вітаємо у Control_RV! 🇺🇦\nОберіть потрібний розділ:",
                menu()
            )

    if "callback_query" in update:
        q = update["callback_query"]

        answers = {
            "alert": "🔔 Стежте за офіційними сповіщеннями про тривогу.",
            "light": "💡 Актуальні графіки шукайте в каналі Control_RV.",
            "region": "📡 Стежте за оновленнями на Рівненщині.",
            "report": "📢 Напишіть наступним повідомленням свою інформацію."
        }

        requests.post(
            f"{BASE_URL}/answerCallbackQuery",
            json={"callback_query_id": q["id"]},
            timeout=20
        )

        send_message(
            q["message"]["chat"]["id"],
            answers.get(q["data"], "Оберіть розділ."),
            menu()
        )

    return "OK"

@app.route("/setup", methods=["GET"])
def setup():
    if not PUBLIC_URL:
        return "Render URL is missing", 500

    result = requests.post(
        f"{BASE_URL}/setWebhook",
        json={"url": PUBLIC_URL + "/webhook"},
        timeout=20
    )

    return result.text
