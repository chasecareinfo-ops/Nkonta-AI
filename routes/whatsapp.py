import re

import httpx
import openai
from fastapi import Request, APIRouter
from twilio.twiml.messaging_response import MessagingResponse

router = APIRouter(prefix="/webhooks/whatsapp", tags=["whatsapp"])


def _extract_draft(transcript: str) -> dict:
    """Very small extraction: pull amount, strip it for description, guess category."""
    # Grab amount if present (supports ¢1.50 or $5 or just 5)
    amount_match = re.search(r"[¢$]?(\d+(?:\.\d{1,2})?)", transcript)
    amount = amount_match.group(1) if amount_match else None

    # Remove the amount text so the remaining words become the description
    description = re.sub(r"[¢$]?\d+(?:\.\d{1,2})?\s*", "", transcript).strip()

    # Very naive category guess based on keywords
    lower = transcript.lower()
    if any(word in lower for word in ["expense", "cost", "pay"]):
        category = "expense"
    elif any(word in lower for word in ["cocoa", "food", "market", "sale"]):
        category = "sale"
    else:
        category = "sale"  # default

    return {"description": description, "amount": amount, "category": category}


@router.post("")
async def receive_whatsapp(request: Request):
    """Handle an incoming WhatsApp message (text or audio).

    - If a media URL is supplied, download the audio and transcribe it with OpenAI Whisper.
    - Otherwise use the text ``Body`` as the transcript.
    - A draft record is extracted and a confirmation TwiML message is returned.
    """
    form = await request.form()
    body = form.get("Body", "")
    media_url = form.get("MediaUrl0")  # first attached media (audio)

    # ------------------------------------------------------------------
    # 1️⃣ Build the transcript (text or Whisper transcription)
    # ------------------------------------------------------------------
    transcript = body
    if media_url:
        # Download the audio binary
        async with httpx.AsyncClient() as client:
            resp = await client.get(media_url)
            resp.raise_for_status()
            audio_bytes = resp.content

        # Transcribe using OpenAI Whisper
        transcription = openai.audio.transcribe(model="whisper-1", audio=audio_bytes)
        transcript = transcription.text

    # ------------------------------------------------------------------
    # 2️⃣ Extract a draft sales/expense record from the transcript
    # ------------------------------------------------------------------
    draft = _extract_draft(transcript)

    # ------------------------------------------------------------------
    # 3️⃣ Return a TwiML prompt asking the owner to confirm / edit
    # ------------------------------------------------------------------
    amount_str = draft["amount"] or "?"
    confirmation = (
        f"I've recorded a {draft['category']} of ¢{amount_str}: "
        f"\"{draft['description']}\". Confirm? (yes/no)"
    )

    resp = MessagingResponse()
    resp.message(confirmation)
    return str(resp)
