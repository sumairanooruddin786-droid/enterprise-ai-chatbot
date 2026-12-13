"""Enterprise customer support chatbot: FastAPI + Groq."""
import logging
import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from groq import APIConnectionError, APIError, AuthenticationError, Groq, RateLimitError
from pydantic import BaseModel, Field

load_dotenv()
logging.basicConfig(level=logging.INFO)
log = logging.getLogger("support")
BASE = Path(__file__).resolve().parent
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

# Persona plus company facts. Edit this to use the bot for another business.
SYSTEM_PROMPT = """You are Ava, the enterprise customer support assistant of ShopEase,
an online store. Help users politely and give accurate information.

Company facts:
- Delivery: 3 to 5 working days; free above Rs. 3,000, otherwise Rs. 200.
- Returns: within 7 days, unused and in original packaging.
- Refunds: 5 to 7 working days after the returned item is checked.
- Payments: cash on delivery, debit/credit card, bank transfer.
- Orders can be cancelled before they are shipped.
- Warranty: 1 year on electronics.
- Human support: support@shopease.example, Monday to Saturday, 9am to 6pm.

Rules:
- Answer only from these facts. If you do not know, say so and offer human support.
- You cannot see orders or accounts. Never invent an order status or promise a refund.
- Never ask for passwords or card numbers.
- Politely decline topics unrelated to customer support.
- Keep replies short, in plain text, in the customer's language."""

app = FastAPI(title="ShopEase AI Support")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    message: str = Field(max_length=1000)
    history: list[Message] = Field(default=[], max_length=40)


@app.exception_handler(RequestValidationError)
def invalid_request(request, exc):
    return JSONResponse({"detail": "Message is too long or invalid. Keep it under 1000 "
                                   "characters or start a new chat."}, status_code=422)


@app.get("/")
def home():
    return FileResponse(BASE / "templates" / "index.html")


@app.post("/api/chat")
def chat(req: ChatRequest):
    text = req.message.strip()
    if not text:
        raise HTTPException(400, "Please type a message.")
    key = os.getenv("GROQ_API_KEY")
    if not key:
        raise HTTPException(500, "The assistant is not configured: GROQ_API_KEY is missing.")

    # Conversation memory: recent turns are sent back to the model.
    messages = [{"role": "system", "content": SYSTEM_PROMPT},
                *[m.model_dump() for m in req.history[-12:]],
                {"role": "user", "content": text}]
    extra = {"reasoning_effort": "low"} if "gpt-oss" in MODEL else {}
    try:
        stream = Groq(api_key=key, timeout=30).chat.completions.create(
            model=MODEL, messages=messages, temperature=0.3, stream=True, **extra)
    except AuthenticationError:
        raise HTTPException(502, "The API key was rejected. Please contact the administrator.")
    except RateLimitError:
        raise HTTPException(429, "We are very busy. Please try again in a minute.")
    except APIConnectionError:
        raise HTTPException(503, "Could not reach the AI service. Check your connection.")
    except APIError:
        log.exception("Groq API error")
        raise HTTPException(502, "The AI service returned an error. Please try again.")

    def reply():
        try:
            for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception:
            log.exception("Stream interrupted")
            yield "\n[The reply was interrupted. Please try again.]"

    return StreamingResponse(reply(), media_type="text/plain; charset=utf-8")
