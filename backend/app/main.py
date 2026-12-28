from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .db import Database
from .routers import call_sim, diagnose, speech, staff
from .services.diagnosis import DiagnosisService
from .services.kb_service import KnowledgeBaseService
from .services.speech import SpeechService
from .telephony import exotel_webhook, twilio_webhook
from .telephony.conversation_engine import ConversationEngine


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Cotton Sahayak API",
        version="1.0.0",
        description="Voice-first, zero-literacy cotton disease and pest helpline backend.",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_origins) + ["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    kb = KnowledgeBaseService(settings.kb_path)
    db = Database(settings.sqlite_db_path)
    diagnosis_svc = DiagnosisService(settings, kb)
    speech_svc = SpeechService(settings)
    call_engine = ConversationEngine(db, diagnosis_svc, settings.kcc_number)

    app.state.settings = settings
    app.state.kb = kb
    app.state.db = db
    app.state.diagnosis = diagnosis_svc
    app.state.speech = speech_svc
    app.state.call_engine = call_engine

    app.include_router(diagnose.router)
    app.include_router(speech.router)
    app.include_router(call_sim.router)
    app.include_router(staff.router)
    app.include_router(twilio_webhook.router)
    app.include_router(exotel_webhook.router)

    @app.get("/api/health")
    def health() -> dict[str, object]:
        return {
            "status": "ok",
            "app": "Cotton Sahayak",
            "mode": "live" if settings.is_live_gemini else "mock",
            "gemini_configured": bool(settings.gemini_api_key.strip()),
            "stt_provider": settings.stt_provider,
            "tts_provider": settings.tts_provider,
            "telephony_provider": settings.telephony_provider,
            "kcc_number": settings.kcc_number,
            "kb_entries": len(kb.list_entries()),
        }

    return app


app = create_app()
