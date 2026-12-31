from fastapi import Request, APIRouter
from twilio.twiml.messaging_response import MessagingResponse

router = APIRouter(prefix="/webhooks/whatsapp", tags=["whatsapp"])


@router.post("")
async def receive_whatsapp(request: Request):
    """Placeholder WhatsApp inbound webhook.

    Twilio posts form data containing either a text ``Body`` or a media URL
    (``MediaUrl0``) for voice notes.  For now we just echo a simple
    confirmation prompt via TwiML; the real extraction/confirmation logic
    will be added later.
    """
    form = await request.form()
    body = form.get("Body", "")
    media_url = form.get("MediaUrl0")  # first attached media (audio)

    # ------------------------------------------------------------------
    # TODO: when we have real extraction,
    #   * if media_url: download audio, call openai Whisper, get transcript
    #   * run extraction prompt on transcript → draft record
    #   * ask user to confirm/edit
    # ------------------------------------------------------------------

    # For now just reply with a static prompt.
    resp = MessagingResponse()
    # Include the received text (if any) so the user sees we captured it.
    message_text = (
        f"Thanks! I {'heard' if media_url else 'received'} your message."
        + (f" Body: {body}" if body else "")
        + " — please confirm or edit the recorded sale/expense."
    )
    resp.message(message_text)
    return str(resp)
