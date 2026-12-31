from fastapi import FastAPI
from routes import whatsapp

app = FastAPI(title="Ghana WhatsApp Sales Assistant")

app.include_router(whatsapp.router)

@app.get("/health", tags=["health"])
def health_check():
    """Simple health‑check endpoint."""
    return {"status": "ok", "service": "whatsapp-assistant"}
