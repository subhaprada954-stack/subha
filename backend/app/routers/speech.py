from __future__ import annotations

from typing import Any

from fastapi import APIRouter, File, Form, Request, UploadFile

from ..schemas import Language, SpeechTTSRequest

router = APIRouter(prefix="/api/speech", tags=["speech"])


@router.post("/tts")
def synthesize_speech(payload: SpeechTTSRequest, request: Request) -> dict[str, Any]:
    speech = request.app.state.speech
    return speech.synthesize_tts(payload.text, payload.language)


@router.post("/stt")
async def transcribe_speech(
    request: Request,
    audio: UploadFile = File(...),
    language: Language = Form("en"),
) -> dict[str, Any]:
    speech = request.app.state.speech
    audio_bytes = await audio.read()
    return speech.transcribe_stt(audio_bytes, audio.content_type or "audio/webm", language)
