"""Twilio media helpers.

Twilio hosts inbound WhatsApp media (voice notes, images, etc.) at authenticated
URLs of the form https://api.twilio.com/2010-04-01/Accounts/<SID>/Messages/<MSID>/Media/<MEDIA_SID>.
You MUST pass HTTP Basic auth with your Account SID + Auth Token to download it.
"""
import logging
import mimetypes
import os
import uuid
from pathlib import Path

import httpx

logger = logging.getLogger(__name__)

TEMP_AUDIO_DIR = Path(__file__).resolve().parent.parent.parent / "temp_audio"
TEMP_AUDIO_DIR.mkdir(parents=True, exist_ok=True)

# WhatsApp voice notes arrive as audio/ogg (opus codec). Map content types to
# sensible file extensions so the file is recognizable on disk and to APIs.
_EXTENSION_BY_CONTENT_TYPE = {
    "audio/ogg": ".ogg",
    "audio/ogg; codecs=opus": ".ogg",
    "audio/mpeg": ".mp3",
    "audio/mp4": ".m4a",
    "audio/amr": ".amr",
    "audio/wav": ".wav",
    "audio/x-wav": ".wav",
}


def _extension_for(content_type: str) -> str:
    base = content_type.split(";")[0].strip().lower()
    if base in _EXTENSION_BY_CONTENT_TYPE:
        return _EXTENSION_BY_CONTENT_TYPE[base]
    guessed = mimetypes.guess_extension(base)
    return guessed or ".bin"


async def download_media(media_url: str, content_type: str) -> Path:
    """Download a Twilio media asset and persist it under temp_audio/.

    Returns the absolute path on disk.
    """
    account_sid = os.environ["TWILIO_ACCOUNT_SID"]
    auth_token = os.environ["TWILIO_AUTH_TOKEN"]

    extension = _extension_for(content_type)
    filename = f"{uuid.uuid4().hex}{extension}"
    dest = TEMP_AUDIO_DIR / filename

    logger.info("Downloading media %s -> %s", media_url, dest)

    async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
        response = await client.get(media_url, auth=(account_sid, auth_token))
        response.raise_for_status()
        dest.write_bytes(response.content)

    logger.info("Saved %d bytes to %s", len(response.content), dest)
    return dest
