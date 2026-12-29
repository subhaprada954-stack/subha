# Cotton Sahayak — 3-Minute Demo Script

Use this script to showcase **zero-literacy UX**, **safety guardrails**, **phone helpline parity**, and the **staff dashboard** in order.

---

### Setup (Before Demo)
1. Terminal 1: `cd backend && python -m uvicorn app.main:app --reload --port 8000`
2. Terminal 2: `cd frontend && npm run dev`
3. Open `http://localhost:5173` in Chrome/Edge (turn speakers ON for auto-speech).
4. Open a second tab to `http://localhost:5173/staff` (Staff Dashboard).

---

### Scene 1 — Spoken Language Picker & Autoplay Recovery (0:00 – 0:30)
- Load `http://localhost:5173`.
- **Point out**: If the browser blocks autoplay, one large pulsing speaker button appears — no text clutter, no login, no password.
- Tap the speaker button (if shown). The app automatically highlights and speaks **తెలుగు (Telugu)**, **हिन्दी (Hindi)**, **English**.
- Tap **English** (or **తెలుగు** / **हिन्दी** to impress multilingual judges).
- **Say**: *"A farmer who cannot read a single word can complete the entire journey just by listening and tapping pictures."*

### Scene 2 — Three-Button Home Screen & Voice Q&A (0:30 – 1:15)
- **Point out** the Home screen has **only three buttons**: **Call**, **Speak**, **Photo**.
- **Point out** the pinned top bar: **Repeat** speaker button + **Kisan Call Centre `1800-180-1551`**.
- Tap **Speak**. Hear the question: *"Which part of your cotton plant has the problem?"*
- Tap **Boll** (or say *"Boll"* using the microphone button).
- Answer **Yes** (giant green tick) to the spoken Pink Bollworm questions.
- **Result screen highlights**:
  - **RED** urgency banner with warning icon.
  - **PEST** badge (strictly separated from **DISEASE**).
  - Simple spoken confidence dots (*"I am very sure about this problem"*).
  - Step-by-step **one picture per step** spoken carousel (use Next/Prev arrows).
  - **Amber shield card**: Chemical dosage is marked `needs_expert_review` — **never read aloud**, directing the farmer to `1800-180-1551`.
- When the diagnosis summary finishes speaking on a chemical treatment, the **6-step one-picture-per-step Safety Rules** viewer auto-opens and speaks each rule aloud (with big Previous / Repeat / Next arrows and quick-tap icon strip). You can also tap the red **Safety Rules** button anytime to replay it.

### Scene 3 — Camera / Photo Diagnosis (1:15 – 1:50)
- Go back Home → tap **Photo**.
- Either hold a cotton image up to the webcam, upload a file, or tap one of the **built-in demo sample cards** (*American Bollworm*, *Aphids & Jassids*, or *Bacterial Blight*).
- Listen for the automatic spoken confirmation prompt, then tap the giant green tick (**Use Photo**).
- Watch the **Thinking** animation, then hear the spoken result.
- **Say**: *"In live mode with `GEMINI_API_KEY` set in `.env`, Gemini Vision classifies the photo strictly against our allowed JSON catalog — it can never invent a chemical or dosage."*

### Scene 4 — Basic Phone Call Simulator (1:50 – 2:25)
- Go back Home → tap **Call**.
- Explain: *"This simulates a farmer calling from a basic feature phone with zero internet or smartphone. Behind the scenes it runs the exact same state machine that our isolated Twilio and Exotel webhooks use."*
- Press **1** (Telugu) → **4** (Boll) → **\*** (Repeat the question) → **1** (Yes) → **1** (Yes) to hear the full voice IVR diagnosis.
- Press **0** to trigger transfer to **Kisan Call Centre `1800-180-1551`**.

### Scene 5 — Staff Dashboard & Safety Audit (2:25 – 3:00)
- Switch to the second tab: `http://localhost:5173/staff`.
- Click **Refresh**.
- Show:
  1. **KPIs**: Total calls/sessions, open escalations, urgent red cases, **Disease / Pest** split.
  2. **Call History**: Filter by channel (`web_voice`, `web_photo`, `phone_sim`), click any row to inspect the full spoken transcript.
  3. **Escalations Queue**: Notice auto-escalations created for urgent red cases, `needs_expert_review` dosages, and KCC button taps. Mark one **In Progress**, add a callback note, and save.
  4. **Knowledge Base JSON**: Open the editor, show `"needs_expert_review": true`, and mention it validates against Pydantic schema before saving.

---

### Bonus Verification Note (Optional Q&A)
If a judge asks *"How do you guarantee the AI doesn't hallucinate pesticide dosages?"*:
- Open `backend/app/services/safety.py` — explain that **every** diagnosis (web, photo, simulator, Twilio, Exotel) passes through `build_safe_result()`, which redacts unverified dosages before speech synthesis.
- Mention the automated test suite (`python -m pytest -v` — 12/12 passing, including an audit across all 14 KB entries in Telugu, Hindi, and English).
