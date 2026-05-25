"""FastAPI entrypoint for the WhatsApp webhook prototype."""
import logging
import os

from dotenv import load_dotenv
from fastapi import FastAPI

from app.routes import whatsapp

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

app = FastAPI(title="WhatsApp AI Webhook", version="0.1.0")

app.include_router(whatsapp.router, prefix="/webhooks", tags=["whatsapp"])


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
