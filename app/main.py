from fastapi import FastAPI
from routes import whatsapp
from database import engine, Base, SessionLocal
from models.sale import Sale

# Ensure tables exist on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Ghana WhatsApp Sales Assistant")

app.include_router(whatsapp.router)

@app.get("/health", tags=["health"])
def health_check():
    """Simple health‑check endpoint."""
    return {"status": "ok", "service": "whatsapp-assistant"}
