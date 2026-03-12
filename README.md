# Multi-Model AI Telegram Bot

A Telegram bot that supports multiple AI models: **Gemini**, **Claude**, **Qwen**, and **ChatGPT** (via Selenium scraper).

## Models

| Model | Backend | API Key Env Var | Login Required |
|-------|---------|-----------------|----------------|
| Gemini (default) | Google Generative AI | `GEMINI_API_KEY` | No |
| Claude | Anthropic API | `ANTHROPIC_API_KEY` | No |
| Qwen | DashScope (OpenAI-compatible) | `QWEN_API_KEY` | No |
| ChatGPT | Selenium scraper | N/A | Yes (`/login`) |

## Setup

### 1. Environment Variables

Copy `.env.example` to `.env` and fill in your keys:

```bash
cp .env.example .env
```

| Variable | Description |
|----------|-------------|
| `TELEGRAM_BOT_TOKEN` | Your Telegram bot token from @BotFather |
| `GEMINI_API_KEY` | Google AI Studio API key |
| `ANTHROPIC_API_KEY` | Anthropic API key |
| `QWEN_API_KEY` | Alibaba DashScope API key |
| `SESSION_FILE_PATH` | Path to ChatGPT session cookies (default: `./session_data.json`) |
| `USER_PREFS_FILE` | Path to user model preferences (default: `./user_prefs.json`) |
| `SELENIUM_REMOTE_URL` | Remote Selenium grid URL (default: `http://selenium:4444/wd/hub`) |

### 2. Run with Docker

```bash
docker compose up -d
```

This starts:
- The bot service
- A Selenium Chrome container with noVNC

### 3. Run Locally

```bash
pip install -r requirements.txt
python bot.py
```

## Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Show welcome message and available commands |
| `/model` | Select AI model (Gemini, Claude, Qwen, ChatGPT) |
| `/chat <message>` | Send a message to the selected model |
| `/login` | Start ChatGPT login flow (only needed for ChatGPT) |
| `/status` | Show current model and ChatGPT login status |

## ChatGPT Login via noVNC

ChatGPT requires browser-based login since it has no public API.

1. Start the Docker services: `docker compose up -d`
2. Open **http://localhost:7900** in your browser (password: `secret`)
3. Send `/login` to the bot in Telegram
4. Watch the Chrome browser in noVNC and complete the login manually
5. Once logged in, the bot saves session cookies for future use

## File Structure

| File | Purpose |
|------|---------|
| `bot.py` | Telegram bot with model selector and command routing |
| `models.py` | API functions: `chat_gemini()`, `chat_claude()`, `chat_qwen()` |
| `scraper.py` | ChatGPT Selenium scraper with remote WebDriver support |
| `docker-compose.yml` | Bot + Selenium Chrome services |
| `requirements.txt` | Python dependencies |
| `.env.example` | Environment variable template |
