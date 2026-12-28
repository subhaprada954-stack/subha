from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")
load_dotenv(ROOT_DIR / "backend" / ".env")


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    demo_mock_mode: bool
    gemini_api_key: str
    gemini_model: str
    stt_provider: str
    tts_provider: str
    sqlite_db_path: Path
    kcc_number: str
    telephony_provider: str
    twilio_account_sid: str
    twilio_auth_token: str
    twilio_phone_number: str
    exotel_api_key: str
    exotel_api_token: str
    exotel_subdomain: str
    exotel_caller_id: str
    cors_origins: tuple[str, ...]
    kb_path: Path

    @property
    def is_live_gemini(self) -> bool:
        return (not self.demo_mock_mode) and bool(self.gemini_api_key.strip())


def get_settings() -> Settings:
    raw_db = os.getenv("SQLITE_DB_PATH", "./data/cotton_sahayak.db")
    db_path = Path(raw_db)
    if not db_path.is_absolute():
        db_path = (ROOT_DIR / "backend" / db_path).resolve()

    cors_raw = os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    )
    origins = tuple(o.strip() for o in cors_raw.split(",") if o.strip())

    kb_path = Path(__file__).resolve().parent / "data" / "knowledge_base.json"

    return Settings(
        demo_mock_mode=_as_bool(os.getenv("DEMO_MOCK_MODE"), default=True),
        gemini_api_key=os.getenv("GEMINI_API_KEY", ""),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
        stt_provider=os.getenv("STT_PROVIDER", "browser").strip().lower(),
        tts_provider=os.getenv("TTS_PROVIDER", "browser").strip().lower(),
        sqlite_db_path=db_path,
        kcc_number=os.getenv("KCC_NUMBER", "1800-180-1551"),
        telephony_provider=os.getenv("TELEPHONY_PROVIDER", "simulator").strip().lower(),
        twilio_account_sid=os.getenv("TWILIO_ACCOUNT_SID", ""),
        twilio_auth_token=os.getenv("TWILIO_AUTH_TOKEN", ""),
        twilio_phone_number=os.getenv("TWILIO_PHONE_NUMBER", ""),
        exotel_api_key=os.getenv("EXOTEL_API_KEY", ""),
        exotel_api_token=os.getenv("EXOTEL_API_TOKEN", ""),
        exotel_subdomain=os.getenv("EXOTEL_SUBDOMAIN", "api.exotel.com"),
        exotel_caller_id=os.getenv("EXOTEL_CALLER_ID", ""),
        cors_origins=origins,
        kb_path=kb_path,
    )
