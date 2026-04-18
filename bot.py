
import os
import time
import requests
import telebot

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN not found in environment variables")

bot = telebot.TeleBot(BOT_TOKEN, parse_mode=None)


def get_telegram_file_url(file_id: str) -> str:
    """
    file_id diye Telegram getFile API call kore direct Telegram file URL return kore
    """
    api_url = f"https://api.telegram.org/bot{BOT_TOKEN}/getFile"
    response = requests.get(api_url, params={"file_id": file_id}, timeout=30)
    data = response.json()

    if not data.get("ok"):
        raise Exception(f"getFile failed: {data}")

    file_path = data["result"]["file_path"]
    return f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_path}"


@bot.message_handler(commands=["start"])
def handle_start(message):
    bot.reply_to(
        message,
        "✅ Helper bot active.\n\nAmake photo pathao, ami tomake photo URL dibo.\n\n/myid diye chat id o dekhte parba."
    )


@bot.message_handler(commands=["myid"])
def handle_myid(message):
    bot.reply_to(message, f"🆔 Your Chat ID:\n{message.chat.id}")


@bot.message_handler(content_types=["photo"])
def handle_photo(message):
    try:
        # Telegram photo array er last item usually highest quality
        file_id = message.photo[-1].file_id
        file_url = get_telegram_file_url(file_id)

        bot.reply_to(
            message,
            f"✅ PHOTO URL READY\n\n{file_url}"
        )

    except Exception as e:
        bot.reply_to(message, f"❌ Error:\n{e}")


@bot.message_handler(content_types=["document"])
def handle_document(message):
    try:
        if message.document and message.document.mime_type and message.document.mime_type.startswith("image/"):
            file_id = message.document.file_id
            file_url = get_telegram_file_url(file_id)

            bot.reply_to(
                message,
                f"✅ IMAGE URL READY\n\n{file_url}"
            )
        else:
            bot.reply_to(message, "📩 Just send an image.")
    except Exception as e:
        bot.reply_to(message, f"❌ Error:\n{e}")


@bot.message_handler(func=lambda message: True)
def fallback(message):
    bot.reply_to(message, "📩 Just send a photo. Ami tomake URL dibo.")


print("Helper URL bot is running...")

while True:
    try:
        bot.infinity_polling(timeout=30, long_polling_timeout=30)
    except Exception as e:
        print("Polling error:", e)
        time.sleep(5)