# WhatsApp AI Webhook — Minimal Prototype

A minimal FastAPI webhook that receives WhatsApp text + voice notes through the
Twilio Sandbox, transcribes voice notes with OpenAI, and replies.

```
whatsapp-ai-webhook/
  README.md
  backend/
    app/
      main.py
      routes/whatsapp.py
      services/twilio_service.py
      services/transcription_service.py
    temp_audio/        # downloaded voice notes land here
    requirements.txt
    .env.example
```

## 1. Install (uv)

[uv](https://docs.astral.sh/uv/) is a fast Python package manager.

```bash
# install uv (one-time)
curl -LsSf https://astral.sh/uv/install.sh | sh

cd backend

# create a venv pinned to Python 3.12
uv venv --python 3.12
source .venv/bin/activate

# install dependencies
uv pip install -r requirements.txt
```

## 2. Configure environment

```bash
cp .env.example .env
# then edit .env with your real credentials
```

You need:

- `TWILIO_ACCOUNT_SID` and `TWILIO_AUTH_TOKEN` — from
  <https://console.twilio.com> (Account Dashboard).
- `TWILIO_WHATSAPP_NUMBER` — the sandbox default is `whatsapp:+14155238886`.
- `OPENAI_API_KEY` — from <https://platform.openai.com/api-keys>.

## 3. Run the server

```bash
uvicorn app.main:app --reload --port 8000
```

Health check: <http://localhost:8000/health>

## 4. Expose with ngrok

Twilio needs a public HTTPS URL to POST webhooks to.

```bash
# install ngrok (one-time): https://ngrok.com/download
ngrok http 8000
```

Copy the `https://<random>.ngrok-free.app` URL — you'll paste it into Twilio.

## 5. Twilio WhatsApp Sandbox setup

1. Go to **Twilio Console → Messaging → Try it out → Send a WhatsApp message**.
2. Follow the sandbox join instructions: send `join <two-words>` from your
   phone's WhatsApp to `+1 415 523 8886`. You'll get a confirmation reply.
3. Switch to the **Sandbox settings** tab.
4. In **"When a message comes in"**, paste:
   `https://<your-ngrok-id>.ngrok-free.app/webhooks/whatsapp`
   Method: `HTTP POST`.
5. Save.

## 6. Test it

**Text message**: send any text from your WhatsApp to the sandbox number.
You should get back: *"Received your text message successfully."*

**Voice note**: tap-and-hold the mic in WhatsApp, record, send. You should
get back: *"Received your voice message successfully."* — and the
transcription will appear in your server logs.

## Expected logs

```
INFO app.routes.whatsapp: Inbound webhook payload: {'From': 'whatsapp:+1...', ...}
INFO app.routes.whatsapp: Voice/media from whatsapp:+1...: https://api.twilio.com/... (audio/ogg)
INFO app.services.twilio_service: Downloading media https://api.twilio.com/... -> .../temp_audio/<uuid>.ogg
INFO app.services.twilio_service: Saved 12345 bytes to .../temp_audio/<uuid>.ogg
INFO app.services.transcription_service: Transcribing .../temp_audio/<uuid>.ogg with gpt-4o-mini-transcribe
INFO app.routes.whatsapp: Transcription: hello this is a test
```

## ffmpeg?

**Not required.** WhatsApp voice notes arrive as `audio/ogg` (opus), which
`gpt-4o-mini-transcribe` accepts natively. No conversion needed.

If you ever want to play the saved `.ogg` files locally on macOS, install
ffmpeg (`brew install ffmpeg`) and use `ffplay temp_audio/<file>.ogg`.

## Troubleshooting

- **401 from Twilio media URL** → wrong SID/auth token in `.env`.
- **Webhook not firing** → confirm ngrok URL is HTTPS and saved in the
  Sandbox settings. Watch the ngrok terminal for inbound requests.
- **OpenAI errors on voice notes** → check the file actually downloaded
  (look in `temp_audio/`) and that `OPENAI_API_KEY` is valid.
