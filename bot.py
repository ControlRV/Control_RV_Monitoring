
import os
import requests
from flask import Flask, request

TOKEN = os.environ["BOT_TOKEN"]
WEBHOOK_URL = os.environ["WEBHOOK_URL"].rstrip("/")
API = f"https://api.telegram.org/bot{TOKEN}"

app = Flask(__name__)

def send_message(chat_id, text, keyboard=None):
    data = {"chat_id": chat_id, "text": text}
    if keyboard:
        data["reply_markup"] = keyboard
    requests.post(f"{API}/sendMessage", json=data, timeout=20)

def main_menu():
    return {
        "inline_keyboard": [
            [{"text": "🔔 Повітряна тривога", "callback_data": "alert"}],
            [{"text": "💡 Графіки відключень", "callback_data": "light"}],
            [{"text": "📡 Ситуація на Рівненщині", "callback_data": "region"}],
            [{"text": "📢 Повідомити інформацію", "callback_data": "report"}],
            [{"text": "📣 Відкрити канал Control_RV",
              "url": "https://t.me/control_rv"}]
        ]
    }

def handle_update(update):
    if "message" in update:
        msg = update["message"]
        chat_id = msg["chat"]["id"]
        text = msg.get("text", "")

        if text == "/start":
            send_message(
                chat_id,
                "Вітаємо у Control_RV Monitoring! 🇺🇦\n\n"
                "Оберіть потрібний розділ у меню:",
                main_menu()
            )
        elif text:
            send_message(
                chat_id,
                "Дякуємо за повідомлення! 🤝\n"
                "Вашу інформацію отримано."
            )

    elif "callback_query" in update:
        query = update["callback_query"]
        chat_id = query["message"]["chat"]["id"]
        data = query["data"]

        answers = {
            "alert": "🔔 Стежте за офіційними сповіщеннями про повітряну тривогу. Бережіть себе!",
            "light": "💡 Актуальні графіки відключень шукайте в публікаціях каналу Control_RV.",
            "region": "📡 Слідкуйте за оновленнями ситуації на Рівненщині у нашому каналі.",
            "report": "📢 Напишіть наступним повідомленням, яку інформацію бажаєте передати."
        }

        requests.post(
            f"{API}/answerCallbackQuery",
            json={"callback_query_id": query["id"]},
            timeout=20
        )

        send_message(chat_id, answers.get(data, "Оберіть розділ меню."), main_menu())

@app.route("/", methods=["GET"])
def home():
    return "Control_RV bot is running!"

@app.route("/webhook", methods=["POST"])
def webhook():
    handle_update(request.get_json(force=True))
    return "OK"

@app.route("/setup", methods=["GET"])
def setup():
    result = requests.post(
        f"{API}/setWebhook",
        json={"url": f"{WEBHOOK_URL}/webhook"},
        timeout=20
    )
    return result.text

if __name__ == "__main__":
    requests.post(
        f"{API}/setWebhook",
        json={"url": f"{WEBHOOK_URL}/webhook"},
        timeout=20
    )
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
