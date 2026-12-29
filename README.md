# Cotton Sahayak

> Voice-first, zero-literacy website and phone helpline that helps cotton farmers identify seed, seedling, and crop diseases (and pests separately) and hear safe step-by-step advice in **Telugu**, **Hindi**, or **English** — with one-tap escalation to **Kisan Call Centre (`1800-180-1551`)**.

---

## Key Features

### Designed for Non-Literate Farmers
- **Zero reading, zero typing**: Every screen speaks automatically in the selected language (`te-IN`, `hi-IN`, `en-IN`).
- **Autoplay-block recovery**: If the browser blocks autoplay, a single large pulsing speaker button unlocks audio on first tap.
- **Persistent Repeat & Expert buttons**: Top bar always shows a large **Repeat** speaker button and **Kisan Call Centre `1800-180-1551`** (`tel:18001801551`).
- **Spoken Language Picker**: Large Telugu, Hindi, and English buttons that speak their names aloud in sequence and on tap.
- **3-Button Home Screen**: Only **Call** (phone icon), **Speak** (microphone), and **Photo** (camera).
- **Picture + Voice Guided Q&A**: Six large plant-part pictures (*Leaf, Stem, Root, Boll, Seed, Seedling*), short one-at-a-time spoken questions, giant green **Yes (✓)** and red **No (✗)** buttons, and live microphone input.
- **Clear Voice Animations**: Distinct **Listening**, **Thinking**, and **Speaking** banners with pulsing rings and animated bars.
- **Actionable Results**: Condition photo, **DISEASE** vs **PEST** badge, **Green / Yellow / Red** urgency banner, simple spoken confidence indicator, and one-picture-per-step spoken carousel.
- **Pesticide Safety**: Auto-opening, one-picture-per-step spoken 6-rule safety checklist (*gloves, mask, eye protection, spray with wind, keep away from children/water, wash hands*) with big Previous/Repeat/Next buttons and quick-tap icon strip.
- **Sunlight Readable**: High-contrast warm off-white background (`#FFFCF5`), bold charcoal text, large touch targets. No login, forms, or passwords.

### Phone Helpline & Isolated Telephony Webhooks
- **Browser Call Simulator** (`Call` button on Home): Feature-phone keypad (`0` expert transfer, `*`/`9` repeat) + voice input using the exact same backend `ConversationEngine` as live phone calls.
- **Twilio Voice Webhook** (`backend/app/telephony/twilio_webhook.py`):
  - `POST /webhooks/twilio/voice` → returns TwiML XML `<Gather>`
  - `POST /webhooks/twilio/gather` → handles DTMF/speech, transfers via `<Dial>` when caller presses `0`
- **Exotel Voice Webhook** (`backend/app/telephony/exotel_webhook.py`):
  - `POST /webhooks/exotel/voice` → returns Exotel JSON gather instructions
  - `POST /webhooks/exotel/gather` → advances conversation or transfers to `1800-180-1551`

### Safety Guardrails & Editable Knowledge Base
- **Editable JSON Knowledge Base** (`backend/app/data/knowledge_base.json`): 14 cotton entries covering **seed**, **seedling**, and **crop** stages:
  - **9 Diseases**: Seed Rot / Damping-Off, Seedling Blight, Bacterial Blight, Alternaria Leaf Spot, Grey Mildew (Dahiya), Cotton Leaf Curl Disease, Fusarium Wilt, Root Rot, Boll Rot.
  - **5 Pests (labelled separately)**: Pink Bollworm, Whitefly, Aphids & Jassids, Thrips, American Bollworm.
- **KB-Only Treatment Rule**: Gemini Vision is constrained strictly to choosing an allowed `entry_id` and `confidence_tier` from the KB catalog. It never invents chemical names or dosages.
- **Deterministic Dosage Redaction** (`backend/app/services/safety.py`): Every result passes through `build_safe_result()`. Any dosage flagged `"needs_expert_review": true` is **withheld and never spoken aloud**; instead, the farmer is prompted to call `1800-180-1551`.
- **Low-Confidence Handling**: When unsure, the app asks for another clear photo and logs an automatic escalation for staff review.

### Staff Dashboard (`/staff`)
- Accessible at `http://localhost:5173/staff` (or via the subtle corner dashboard icon in the farmer app).
- **Overview KPIs**: Total calls/sessions, open escalations, urgent red cases, disease vs pest split, `MOCK` vs `LIVE` mode badge.
- **Call History**: Filter by channel (`web_voice`, `web_photo`, `phone_sim`, `twilio`, `exotel`), language, and type; click any row for full turn-by-turn transcripts.
- **Escalations Queue**: Update status (`open` → `in_progress` → `resolved`) and save callback notes.
- **KB JSON Editor**: View, edit, validate against Pydantic schema, and save `knowledge_base.json` live.

---

## Project Structure

```text
hack/
├── .env.example
├── README.md
├── DEMO_SCRIPT.md
├── backend/
│   ├── requirements.txt
│   ├── pytest.ini
│   ├── scripts/generate_assets.py
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── db.py
│   │   ├── schemas.py
│   │   ├── data/knowledge_base.json
│   │   ├── services/
│   │   │   ├── kb_service.py
│   │   │   ├── safety.py
│   │   │   ├── diagnosis.py
│   │   │   ├── speech.py
│   │   │   └── i18n_prompts.py
│   │   ├── telephony/
│   │   │   ├── conversation_engine.py
│   │   │   ├── twilio_webhook.py
│   │   │   └── exotel_webhook.py
│   │   └── routers/
│   │       ├── diagnose.py
│   │       ├── speech.py
│   │       ├── call_sim.py
│   │       └── staff.py
│   └── tests/
│       ├── test_safety.py
│       ├── test_diagnosis.py
│       └── test_webhooks.py
└── frontend/
    ├── public/images/          # 34 crisp offline visual assets (swappable with real field photos)
    ├── src/
    │   ├── api.ts
    │   ├── i18n.ts
    │   ├── types.ts
    │   ├── voice.ts
    │   ├── App.tsx
    │   ├── components/
    │   ├── screens/
    │   └── staff/
    ├── package.json
    └── vite.config.ts
```

---

## Quick Start (Zero-Key Demo Mock Mode)

Works out of the box **without any API keys**.

### 1. Start the FastAPI Backend
```powershell
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```
API health check: `http://127.0.0.1:8000/api/health`  
Interactive Swagger docs: `http://127.0.0.1:8000/docs`

### 2. Start the React Frontend
In a second terminal:
```powershell
cd frontend
npm install
npm run dev
```
Open:
- **Farmer Voice-First App**: `http://localhost:5173`
- **Staff Dashboard**: `http://localhost:5173/staff`

---

## Switching to Live Mode (Gemini Vision & Backend Speech)

Copy `.env.example` to `.env` in the project root:
```env
DEMO_MOCK_MODE=false
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash

# Optional backend speech providers:
# STT_PROVIDER: browser | gemini
# TTS_PROVIDER: browser | gtts
STT_PROVIDER=gemini
TTS_PROVIDER=gtts
```
Restart the backend. `/api/health` and the Staff Dashboard badge will automatically switch from `DEMO MOCK MODE` to `LIVE GEMINI`.

---

## Connecting Twilio or Exotel

1. Expose your local backend using HTTPS (e.g., ngrok or cloud deployment).
2. **Twilio**: Set your Twilio phone number's Voice webhook (`HTTP POST`) to `https://<your-domain>/webhooks/twilio/voice`.
3. **Exotel**: Point your Exotel Voice Passthru applet to `https://<your-domain>/webhooks/exotel/voice`.
4. All phone calls immediately persist into SQLite and appear in `/staff` with channel `twilio` or `exotel`.

---

## Running Tests

```powershell
# Backend tests (12 tests: KB schema, all-entry dosage redaction audit, low-confidence escalation, staff/KB validation, call simulator, Twilio & Exotel webhooks)
cd backend
python -m pytest -v

# Frontend production build verification
cd ../frontend
npm run build
```

---

## Realistic Cotton Photos & Offline Visual Assets

`frontend/public/images/` contains 34 local 600×600 PNG assets so the prototype works reliably offline:
- **6 realistic cotton field photographs** (`part_leaf.png`, `part_boll.png`, `part_seed.png`, `part_seedling.png`, `pest_aphids_jassids.png`, `pest_american_bollworm.png`).
- **Remaining plant-part, disease, pest, action-step, and safety icons**: crisp, high-contrast local PNGs (generated by `backend/scripts/generate_assets.py`). Replace any file in `frontend/public/images/` with a verified agricultural field photo using the exact same filename (e.g., `dis_bacterial_blight.png`, `pest_pink_bollworm.png`) — no code changes needed.
