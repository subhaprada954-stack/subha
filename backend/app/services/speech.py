from __future__ import annotations

import base64
from io import BytesIO
from typing import Any

from ..config import Settings
from ..schemas import Language

LANG_TO_BCP47: dict[Language, str] = {
    "te": "te-IN",
    "hi": "hi-IN",
    "en": "en-IN",
}


class SpeechService:
    """
    Multilingual STT/TTS provider abstraction for Telugu, Hindi, and English.

    In default zero-key mock mode (or when provider='browser'), the frontend uses
    the browser Web Speech API seamlessly. When TTS_PROVIDER=gtts or
    STT_PROVIDER=gemini with API keys, the backend produces MP3 audio / transcripts.
    """

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def synthesize_tts(self, text: str, language: Language) -> dict[str, Any]:
        cleaned = text.strip()
        if not cleaned:
            return {
                "provider": "browser",
                "language": language,
                "locale": LANG_TO_BCP47[language],
                "audio_data_url": None,
                "text": "",
            }

        if (not self._settings.demo_mock_mode) and self._settings.tts_provider == "gtts":
            try:
                from gtts import gTTS

                buf = BytesIO()
                tts = gTTS(text=cleaned, lang=language, slow=False)
                tts.write_to_fp(buf)
                encoded = base64.b64encode(buf.getvalue()).decode("ascii")
                return {
                    "provider": "gtts",
                    "language": language,
                    "locale": LANG_TO_BCP47[language],
                    "audio_data_url": f"data:audio/mpeg;base64,{encoded}",
                    "text": cleaned,
                }
            except Exception:
                pass

        return {
            "provider": "browser",
            "language": language,
            "locale": LANG_TO_BCP47[language],
            "audio_data_url": None,
            "text": cleaned,
        }

    def transcribe_stt(
        self, audio_bytes: bytes, content_type: str, language: Language
    ) -> dict[str, Any]:
        if (
            self._settings.is_live_gemini
            and self._settings.stt_provider == "gemini"
            and audio_bytes
        ):
            try:
                from google import genai
                from google.genai import types

                lang_name = {"te": "Telugu", "hi": "Hindi", "en": "English"}[language]
                client = genai.Client(api_key=self._settings.gemini_api_key)
                resp = client.models.generate_content(
                    model=self._settings.gemini_model,
                    contents=[
                        types.Part.from_bytes(
                            data=audio_bytes,
                            mime_type=content_type or "audio/webm",
                        ),
                        f"Transcribe this short farmer voice message spoken in {lang_name}. Return only the spoken words.",
                    ],
                )
                return {
                    "provider": "gemini",
                    "language": language,
                    "transcript": (resp.text or "").strip(),
                }
            except Exception:
                pass

        return {
            "provider": "browser",
            "language": language,
            "transcript": "",
            "message": "Use browser SpeechRecognition or tap picture buttons in mock mode.",
        }
