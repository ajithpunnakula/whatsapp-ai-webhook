"""WhatsApp inbound webhook.

Twilio POSTs application/x-www-form-urlencoded to this endpoint whenever a user
in the WhatsApp Sandbox messages your sandbox number. Key form fields:

  From                e.g. "whatsapp:+12345550123"
  Body                text message body (empty for media-only messages)
  NumMedia            number of media attachments (string, e.g. "0" or "1")
  MediaUrl0..N        URLs to download each media attachment (auth required)
  MediaContentType0   MIME type of each media attachment, e.g. "audio/ogg"

Reply via TwiML <Response><Message>...</Message></Response>. Twilio reads the
response body and delivers it back to the WhatsApp user.
"""
import logging

from fastapi import APIRouter, Request, Response
from twilio.twiml.messaging_response import MessagingResponse

from app.services import transcription_service, twilio_service

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/whatsapp")
async def whatsapp_webhook(request: Request) -> Response:
    form = await request.form()
    payload = dict(form)
    logger.info("Inbound webhook payload: %s", payload)

    sender = payload.get("From", "")
    body = payload.get("Body", "")
    num_media = int(payload.get("NumMedia", "0") or 0)

    twiml = MessagingResponse()

    if num_media > 0:
        # Voice note / media path. We only handle MediaUrl0 in this MVP — Twilio
        # may send multiple media in one message, but voice notes are always 1.
        media_url = payload.get("MediaUrl0", "")
        content_type = payload.get("MediaContentType0", "")
        logger.info("Voice/media from %s: %s (%s)", sender, media_url, content_type)

        try:
            audio_path = await twilio_service.download_media(media_url, content_type)
            transcript = await transcription_service.transcribe(audio_path)
            logger.info("Transcription: %s", transcript)
        except Exception:
            logger.exception("Failed to process voice note")
            twiml.message("Sorry — I couldn't process that voice message.")
            return Response(content=str(twiml), media_type="application/xml")

        twiml.message("Received your voice message successfully.")
    else:
        # Plain text path.
        logger.info("Text from %s: %s", sender, body)
        twiml.message("Received your text message successfully.")

    return Response(content=str(twiml), media_type="application/xml")
