import json
import logging
import os

from dotenv import load_dotenv
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
)

import models
import scraper

load_dotenv()

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
USER_PREFS_FILE = os.getenv("USER_PREFS_FILE", "./user_prefs.json")

MODELS = ["Gemini", "Claude", "Qwen", "ChatGPT"]
DEFAULT_MODEL = "Gemini"

MODEL_FUNCTIONS = {
    "Gemini": models.chat_gemini,
    "Claude": models.chat_claude,
    "Qwen": models.chat_qwen,
}


def _load_prefs() -> dict:
    if os.path.exists(USER_PREFS_FILE):
        try:
            with open(USER_PREFS_FILE, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass
    return {}


def _save_prefs(prefs: dict):
    os.makedirs(os.path.dirname(USER_PREFS_FILE) or ".", exist_ok=True)
    with open(USER_PREFS_FILE, "w") as f:
        json.dump(prefs, f, indent=2)


def _get_user_model(user_id: int) -> str:
    prefs = _load_prefs()
    return prefs.get(str(user_id), DEFAULT_MODEL)


def _set_user_model(user_id: int, model: str):
    prefs = _load_prefs()
    prefs[str(user_id)] = model
    _save_prefs(prefs)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Welcome to Multi-Model AI Bot!\n\n"
        "Commands:\n"
        "/model \u2014 Select AI model (Gemini, Claude, Qwen, ChatGPT)\n"
        "/chat <message> \u2014 Send a message to the selected model\n"
        "/login \u2014 Login to ChatGPT (only needed for ChatGPT model)\n"
        "/status \u2014 Check current model and login status"
    )


async def model_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    current = _get_user_model(update.effective_user.id)
    buttons = []
    for m in MODELS:
        label = f"\u2713 {m}" if m == current else m
        buttons.append(InlineKeyboardButton(label, callback_data=f"model:{m}"))
    keyboard = InlineKeyboardMarkup([buttons])
    await update.message.reply_text(
        f"Current model: {current}\nSelect a model:", reply_markup=keyboard
    )


async def model_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    model = query.data.split(":", 1)[1]
    if model not in MODELS:
        await query.edit_message_text("Unknown model.")
        return
    _set_user_model(query.from_user.id, model)
    await query.edit_message_text(f"Model set to: {model}")


async def login_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Starting ChatGPT login flow...\n"
        "If using noVNC, open http://localhost:7900 to watch the browser."
    )
    result = scraper.login()
    await update.message.reply_text(f"{result['status'].upper()}: {result['message']}")


async def chat_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message.text
    if message is None:
        await update.message.reply_text("Please provide a message: /chat <your message>")
        return

    # Strip the /chat command prefix
    prefix = "/chat"
    if message.startswith(prefix + "@"):
        idx = message.index(" ") if " " in message else len(message)
        text = message[idx:].strip()
    elif message.startswith(prefix):
        text = message[len(prefix):].strip()
    else:
        text = message.strip()

    if not text:
        await update.message.reply_text("Please provide a message: /chat <your message>")
        return

    user_id = update.effective_user.id
    model = _get_user_model(user_id)

    if model == "ChatGPT":
        if not scraper.is_logged_in():
            await update.message.reply_text("Not logged in to ChatGPT. Use /login first.")
            return
        await update.message.reply_text("Sending to ChatGPT...")
        try:
            response = scraper.send_message(text)
        except RuntimeError as e:
            await update.message.reply_text(f"Error: {e}")
            return
    else:
        chat_fn = MODEL_FUNCTIONS[model]
        await update.message.reply_text(f"Sending to {model}...")
        try:
            response = chat_fn(text)
        except RuntimeError as e:
            await update.message.reply_text(f"Error: {e}")
            return
        except Exception as e:
            logger.error("API call to %s failed: %s", model, e)
            await update.message.reply_text(f"Error calling {model}: {e}")
            return

    await update.message.reply_text(response)


async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    model = _get_user_model(update.effective_user.id)
    logged_in = scraper.is_logged_in()
    chatgpt_status = "Logged in" if logged_in else "Not logged in"
    await update.message.reply_text(
        f"Selected model: {model}\n"
        f"ChatGPT login: {chatgpt_status}"
    )


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("model", model_cmd))
    app.add_handler(CallbackQueryHandler(model_callback, pattern=r"^model:"))
    app.add_handler(CommandHandler("login", login_cmd))
    app.add_handler(CommandHandler("chat", chat_cmd))
    app.add_handler(CommandHandler("status", status_cmd))

    logger.info("Bot starting...")
    app.run_polling()


if __name__ == "__main__":
    main()
