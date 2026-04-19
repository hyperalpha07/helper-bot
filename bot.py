import os
import time
import base64
import requests
import telebot

BOT_TOKEN = os.getenv("BOT_TOKEN")
IMGBB_API_KEY = os.getenv("IMGBB_API_KEY")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN not found in environment variables")

if not IMGBB_API_KEY:
    raise ValueError("IMGBB_API_KEY not found in environment variables")

bot = telebot.TeleBot(BOT_TOKEN, parse_mode=None)


def download_telegram_file(file_id: str) -> bytes:
    # Step 1: get file path from Telegram
    get_file_url = f"https://api.telegram.org/bot{BOT_TOKEN}/getFile"
    r = requests.get(get_file_url, params={"file_id": file_id}, timeout=30)
    data = r.json()

    if not data.get("ok"):
        raise Exception(f"Telegram getFile failed: {data}")

    file_path = data["result"]["file_path"]

    # Step 2: download actual file bytes
    file_url = f"https://api.telegram.org/file/bot{BOT_TOKEN}/{file_path}"
    file_res = requests.get(file_url, timeout=60)

    if file_res.status_code != 200:
        raise Exception(f"Failed to download Telegram file: {file_res.status_code}")

    return file_res.content


def upload_to_imgbb(file_bytes: bytes) -> str:
    encoded_image = base64.b64encode(file_bytes).decode("utf-8")

    url = "https://api.imgbb.com/1/upload"
    payload = {
        "key": IMGBB_API_KEY,
        "image": encoded_image
    }

    r = requests.post(url, data=payload, timeout=60)
    data = r.json()

    if not data.get("success"):
        raise Exception(f"ImgBB upload failed: {data}")

    return data["data"]["url"]


@bot.message_handler(commands=["start"])
def handle_start(message):
    bot.reply_to(
        message,
        "✅ Public URL Helper Bot active.\n\nAmake photo pathao, ami tomake clean public image URL dibo.\n\n/myid diye chat id o dekhte parba."
    )


@bot.message_handler(commands=["myid"])
def handle_myid(message):
    bot.reply_to(message, f"🆔 Your Chat ID:\n{message.chat.id}")


@bot.message_handler(content_types=["photo"])
def handle_photo(message):
    try:
        wait_msg = bot.reply_to(message, "⏳ Upload hocche...")

        # highest quality photo
        file_id = message.photo[-1].file_id

        file_bytes = download_telegram_file(file_id)
        public_url = upload_to_imgbb(file_bytes)

        bot.edit_message_text(
            text=f"✅ PUBLIC URL READY\n\n{public_url}",
            chat_id=wait_msg.chat.id,
            message_id=wait_msg.message_id
        )

    except Exception as e:
        bot.reply_to(message, f"❌ Error:\n{e}")


@bot.message_handler(content_types=["document"])
def handle_document(message):
    try:
        if message.document and message.document.mime_type and message.document.mime_type.startswith("image/"):
            wait_msg = bot.reply_to(message, "⏳ Upload hocche...")

            file_id = message.document.file_id
            file_bytes = download_telegram_file(file_id)
            public_url = upload_to_imgbb(file_bytes)

            bot.edit_message_text(
                text=f"✅ PUBLIC URL READY\n\n{public_url}",
                chat_id=wait_msg.chat.id,
                message_id=wait_msg.message_id
            )
        else:
            bot.reply_to(message, "📩 Just send an image.")
    except Exception as e:
        bot.reply_to(message, f"❌ Error:\n{e}")


@bot.message_handler(func=lambda message: True)
def fallback(message):
    bot.reply_to(message, "📩 Just send a photo. Ami tomake public URL dibo.")


print("Public URL helper bot is running...")

while True:
    try:
        bot.infinity_polling(timeout=30, long_polling_timeout=30)
    except Exception as e:
        print("Polling error:", e)
        time.sleep(5)
