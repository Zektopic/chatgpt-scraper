# ChatGPT Scraper

Telegram bot + FastAPI backend that interacts with ChatGPT via Selenium browser automation. Supports login persistence and full unicode/emoji character handling.

## Features

- **Telegram Bot** — `/login`, `/chat <message>`, `/status` commands
- **FastAPI API** — `POST /signin`, `POST /chat`, `GET /status` endpoints
- **Selenium Scraper** — Uses undetected-chromedriver to avoid bot detection
- **Session Persistence** — Cookies saved to disk, reused across restarts
- **Unicode Support** — All characters (emoji, CJK, RTL, etc.) handled via JS injection

## Setup

### Environment Variables

Copy `.env.example` to `.env` and fill in:

```
TELEGRAM_BOT_TOKEN=your-bot-token
SESSION_FILE_PATH=./session_data.json
CHROME_BINARY_PATH=           # optional, leave empty for default
```

### Run Locally

```bash
pip install -r requirements.txt

# Start the API
uvicorn main:app --host 0.0.0.0 --port 8000

# Start the Telegram bot (separate terminal)
python bot.py
```

### Run with Docker

```bash
docker compose up --build
```

This starts both the FastAPI server (port 8000) and the Telegram bot via supervisord. Session data is persisted in a Docker volume.

## API Usage

**Login:**
```bash
curl -X POST http://localhost:8000/signin
```

**Chat:**
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, ChatGPT!"}'
```

**Status:**
```bash
curl http://localhost:8000/status
```

## Telegram Bot Usage

1. Start a chat with your bot
2. `/start` — See available commands
3. `/login` — Trigger ChatGPT login (headless browser)
4. `/chat What is the meaning of life?` — Send a message
5. `/status` — Check if logged in
