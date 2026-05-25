"""OpenAI speech-to-text wrapper.

Uses gpt-4o-mini-transcribe — the latest lightweight transcription model.
It accepts audio/ogg (opus) directly, so WhatsApp voice notes work without
needing ffmpeg conversion.
"""
import logging
import os
from pathlib import Path

from openai import AsyncOpenAI

logger = logging.getLogger(__name__)

MODEL = "gpt-4o-mini-transcribe"

_client: AsyncOpenAI | None = None


def _get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(api_key=os.environ["OPENAI_API_KEY"])
    return _client


async def transcribe(audio_path: Path) -> str:
    """Transcribe an audio file and return plain text."""
    logger.info("Transcribing %s with %s", audio_path, MODEL)
    client = _get_client()
    with audio_path.open("rb") as audio_file:
        result = await client.audio.transcriptions.create(
            model=MODEL,
            file=audio_file,
        )
    return result.text
