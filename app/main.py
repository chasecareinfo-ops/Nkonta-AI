from fastapi import FastAPI

app = FastAPI(title="Ghana WhatsApp Sales Assistant")

@app.get("/health", tags=["health"])
def health_check():
    """Simple health‑check endpoint."""
    return {"status": "ok", "service": "whatsapp-assistant"}
