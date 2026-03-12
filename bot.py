import logging
import os

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
)

import scraper

load_dotenv()

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "1946860545:AAH7cXKE46DqLxG6opbJfZ8Fa7Am-x5OtCQ")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome to ChatGPT Scraper Bot!\n\n"
        "Commands:\n"
        "/login — Start ChatGPT login flow\n"
        "/chat <message> — Send a message to ChatGPT\n"
        "/status — Check login status"
    )


async def login_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Starting ChatGPT login flow... This may take a moment.")
    result = scraper.login()
    await update.message.reply_text(f"{result['status'].upper()}: {result['message']}")


async def chat_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Everything after /chat is the message — supports all unicode/emoji/special chars
    message = update.message.text
    if message is None:
        await update.message.reply_text("Please provide a message: /chat <your message>")
        return

    # Strip the /chat command prefix
    prefix = "/chat"
    if message.startswith(prefix + "@"):
        # Handle /chat@botname format
        idx = message.index(" ") if " " in message else len(message)
        text = message[idx:].strip()
    elif message.startswith(prefix):
        text = message[len(prefix):].strip()
    else:
        text = message.strip()

    if not text:
        await update.message.reply_text("Please provide a message: /chat <your message>")
        return

    if not scraper.is_logged_in():
        await update.message.reply_text("Not logged in. Use /login first.")
        return

    await update.message.reply_text("Sending to ChatGPT...")
    try:
        response = scraper.send_message(text)
        await update.message.reply_text(response)
    except RuntimeError as e:
        await update.message.reply_text(f"Error: {e}")


async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logged_in = scraper.is_logged_in()
    state = "Logged in" if logged_in else "Not logged in"
    await update.message.reply_text(f"Status: {state}")


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("login", login_cmd))
    app.add_handler(CommandHandler("chat", chat_cmd))
    app.add_handler(CommandHandler("status", status_cmd))

    logger.info("Bot starting...")
    app.run_polling()


if __name__ == "__main__":
    main()
