import logging
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

import scraper

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="ChatGPT Scraper API")


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    message: str
    response: str


class StatusResponse(BaseModel):
    logged_in: bool


class SigninResponse(BaseModel):
    status: str
    message: str


@app.post("/signin", response_model=SigninResponse)
def signin():
    """Trigger Selenium-based ChatGPT login and persist cookies."""
    result = scraper.login()
    if result["status"] != "success":
        raise HTTPException(status_code=500, detail=result["message"])
    return result


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    """Send a message to ChatGPT using the saved session."""
    if not scraper.is_logged_in():
        raise HTTPException(status_code=401, detail="Not logged in. Call /signin first.")
    try:
        response = scraper.send_message(req.message)
        return ChatResponse(message=req.message, response=response)
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))


@app.get("/status", response_model=StatusResponse)
def status():
    """Return whether a login session exists."""
    return StatusResponse(logged_in=scraper.is_logged_in())
