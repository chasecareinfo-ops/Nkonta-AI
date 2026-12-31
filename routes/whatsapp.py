import re

import openai
from fastapi import Request, APIRouter
from twilio.twiml.messaging_response import MessagingResponse
from sqlalchemy.orm import Session

from database import SessionLocal, engine
from models.sale import Sale

router = APIRouter(prefix="/webhooks/whatsapp", tags=["whatsapp"])

# Simple in‑memory store for the draft that should be confirmed.
# Keyed by the sender's WhatsApp number (the ``From`` field).
pending_drafts: dict = {}


def _extract_draft(transcript: str) -> dict:
    """Very small extraction: pull amount, strip it for description, guess category."""
    amount_match = re.search(r"[¢$]?(\d+(?:\.\d{1,2})?)", transcript)
    amount = amount_match.group(1) if amount_match else None

    description = re.sub(r"[¢$]?\d+(?:\.\d{1,2})?\s*", "", transcript).strip()

    lower = transcript.lower()
    if any(word in lower for word in ["expense", "cost", "pay"]):
        category = "expense"
    elif any(word in lower for word in ["cocoa", "food", "market", "sale"]):
        category = "sale"
    else:
        category = "sale"

    return {"description": description, "amount": amount, "category": category}


@router.post("")
async def receive_whatsapp(request: Request):
    """Handle an incoming WhatsApp message (text or audio).

    - If a media URL is supplied, download the audio and transcribe it with OpenAI Whisper.
    - Otherwise use the text ``Body`` as the transcript.
    - A draft record is extracted and a confirmation TwiML message is returned.
    - If the reply is ``yes``/``no`` the draft is either saved or rejected.
    """
    form = await request.form()
    body = form.get("Body", "")
    media_url = form.get("MediaUrl0")
    sender = form.get("From", "")  # e.g. whatsapp:+1234567890

    # ------------------------------------------------------------------
    # 1️⃣ Build the transcript
    # ------------------------------------------------------------------
    transcript = body
    if media_url:
        async with request.client() as client:
            # httpx.AsyncClient is available via request.app; here we use a simple synchronously get via httpx
            pass
        # Use httpx to download the audio
        async with httpx.AsyncClient() as client:
            resp = await client.get(media_url)
            resp.raise_for_status()
            audio_bytes = resp.content

        transcription = openai.audio.transcribe(model="whisper-1", audio=audio_bytes)
        transcript = transcription.text

    # ------------------------------------------------------------------
    # 2️⃣ If this is a confirmation (yes/no) handle it
    # ------------------------------------------------------------------
    if body.strip().lower() in {"yes", "no"}:
        draft = pending_drafts.get(sender)
        if not draft:
            # Nothing to confirm – just ask again
            resp = MessagingResponse()
            resp.message(
                "I'm not sure what you're confirming. Please send a voice note or text describing a sale or expense first."
            )
            return str(resp)

        if body.strip().lower() == "yes":
            # Persist the draft
            db: Session = SessionLocal()
            try:
                sale = Sale(
                    description=draft["description"],
                    amount=float(draft["amount"]) if draft["amount"] else 0.0,
                    category=draft["category"],
                )
                db.add(sale)
                db.commit()
                db.close()
                # Clear the pending draft
                pending_drafts.pop(sender, None)
                resp = MessagingResponse()
                resp.message(
                    f"Great! I've saved a {draft['category']} of ¢{draft['amount'] or '0'}: \"{draft['description']}\"."
                )
                return str(resp)
            except Exception as e:
                db.rollback()
                db.close()
                resp = MessagingResponse()
                resp.message(f"Sorry, I couldn't save the record. Error: {e}")
                return str(resp)
        else:  # "no"
            # Ask for correction
            pending_drafts[sender] = draft  # keep it so they can edit
            resp = MessagingResponse()
            resp.message(
                "Got it – let's try again. Could you please describe the sale/expense again, or tell me what should change?"
            )
            return str(resp)

    # ------------------------------------------------------------------
    # 3️⃣ Normal inbound: extract draft and store for later confirmation
    # ------------------------------------------------------------------
    draft = _extract_draft(transcript)
    pending_drafts[sender] = draft

    amount_str = draft["amount"] or "?"
    confirmation = (
        f"I've recorded a {draft['category']} of ¢{amount_str}: "
        f"\"{draft['description']}\". Confirm? (yes/no)"
    )

    resp = MessagingResponse()
    resp.message(confirmation)
    return str(resp)
