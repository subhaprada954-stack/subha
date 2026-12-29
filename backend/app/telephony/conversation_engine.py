from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from ..db import Database
from ..schemas import ChannelType, Language, PlantPart, SafeDiagnosisResult
from ..services.diagnosis import DiagnosisService
from ..services.i18n_prompts import (
    IVR_PROMPTS,
    VOICE_EXPERT_WORDS,
    VOICE_NO_WORDS,
    VOICE_PART_KEYWORDS,
    VOICE_REPEAT_WORDS,
    VOICE_YES_WORDS,
)

DTMF_TO_LANG: dict[str, Language] = {"1": "te", "2": "hi", "3": "en"}
DTMF_TO_PART: dict[str, PlantPart] = {
    "1": "leaf",
    "2": "stem",
    "3": "root",
    "4": "boll",
    "5": "seed",
    "6": "seedling",
}


@dataclass
class EngineReply:
    session_id: str
    stage: str
    language: Language
    spoken_text: str
    should_transfer: bool = False
    transfer_number: str | None = None
    hangup: bool = False
    result: SafeDiagnosisResult | None = None
    options: list[dict[str, str]] | None = None


class ConversationEngine:
    """
    Shared, channel-agnostic voice conversation state machine.

    Drives:
    - Browser Phone Call Simulator (/api/call-sim/*)
    - Twilio Voice Webhook (/webhooks/twilio/*)
    - Exotel Voice Webhook (/webhooks/exotel/*)
    """

    def __init__(self, db: Database, diagnosis: DiagnosisService, kcc_number: str) -> None:
        self._db = db
        self._diagnosis = diagnosis
        self._kcc_number = kcc_number

    def _load_state(self, session_id: str) -> dict[str, Any]:
        sess = self._db.get_session(session_id)
        if sess and sess.get("state_json"):
            try:
                return json.loads(sess["state_json"])
            except Exception:
                pass
        return {
            "stage": "choose_language",
            "language": "en",
            "plant_part": None,
            "current_question_id": None,
            "answers": {},
            "last_prompt": IVR_PROMPTS["welcome_multilingual"]["en"],
        }

    def _save_state(self, session_id: str, state: dict[str, Any], **session_fields: Any) -> None:
        self._db.update_session(
            session_id,
            language=state.get("language", "en"),
            plant_part=state.get("plant_part"),
            state_json=json.dumps(state, ensure_ascii=False),
            **session_fields,
        )

    def start_call(
        self,
        *,
        channel: ChannelType,
        caller_number: str = "unknown",
        session_id: str | None = None,
    ) -> EngineReply:
        sid = self._db.create_or_get_session(
            session_id=session_id,
            channel=channel,
            language="en",
            caller_number=caller_number,
        )
        welcome = IVR_PROMPTS["welcome_multilingual"]["en"]
        state = {
            "stage": "choose_language",
            "language": "en",
            "plant_part": None,
            "current_question_id": None,
            "answers": {},
            "last_prompt": welcome,
        }
        self._save_state(sid, state)
        self._db.add_turn(sid, "assistant", welcome, {"channel": channel, "stage": "choose_language"})
        return EngineReply(
            session_id=sid,
            stage="choose_language",
            language="en",
            spoken_text=welcome,
            options=[
                {"dtmf": "1", "label": "తెలుగు (Telugu)"},
                {"dtmf": "2", "label": "हिन्दी (Hindi)"},
                {"dtmf": "3", "label": "English"},
                {"dtmf": "0", "label": f"Expert {self._kcc_number}"},
            ],
        )

    def handle_turn(
        self,
        *,
        session_id: str,
        channel: ChannelType,
        dtmf: str | None = None,
        speech_text: str | None = None,
    ) -> EngineReply:
        sid = self._db.create_or_get_session(session_id=session_id, channel=channel)
        state = self._load_state(sid)
        lang: Language = state.get("language", "en")  # type: ignore[assignment]
        stage: str = state.get("stage", "choose_language")

        raw_input = (dtmf or "").strip() or (speech_text or "").strip()
        norm = raw_input.lower()
        self._db.add_turn(sid, "farmer", raw_input or "[silence]", {"channel": channel, "stage": stage, "dtmf": dtmf})

        # Global shortcuts on every stage
        if dtmf == "0" or any(w in norm for w in VOICE_EXPERT_WORDS):
            return self._escalate(sid, channel, lang, state, reason="caller_pressed_expert")

        if dtmf in {"9", "*"} or any(w in norm for w in VOICE_REPEAT_WORDS):
            prompt = state.get("last_prompt") or IVR_PROMPTS["welcome_multilingual"][lang]
            self._db.add_turn(sid, "assistant", prompt, {"stage": stage, "repeated": True})
            return EngineReply(
                session_id=sid,
                stage=stage,
                language=lang,
                spoken_text=prompt,
                options=self._options_for_stage(stage, lang),
            )

        # Stage 1: Language Selection
        if stage == "choose_language":
            chosen: Language | None = DTMF_TO_LANG.get(dtmf or "")
            if chosen is None:
                if "telugu" in norm or "తెలుగు" in norm:
                    chosen = "te"
                elif "hindi" in norm or "हिन्दी" in norm or "हिंदी" in norm:
                    chosen = "hi"
                elif "english" in norm:
                    chosen = "en"
            if chosen is None:
                prompt = IVR_PROMPTS["welcome_multilingual"][lang]
                self._db.add_turn(sid, "assistant", prompt, {"stage": stage})
                return EngineReply(
                    session_id=sid,
                    stage=stage,
                    language=lang,
                    spoken_text=prompt,
                    options=self._options_for_stage(stage, lang),
                )

            state["language"] = chosen
            state["stage"] = "choose_part"
            prompt = IVR_PROMPTS["ask_part"][chosen]
            state["last_prompt"] = prompt
            self._save_state(sid, state)
            self._db.add_turn(sid, "assistant", prompt, {"stage": "choose_part"})
            return EngineReply(
                session_id=sid,
                stage="choose_part",
                language=chosen,
                spoken_text=prompt,
                options=self._options_for_stage("choose_part", chosen),
            )

        # Stage 2: Plant Part Selection
        if stage == "choose_part":
            part = self._match_part(dtmf, norm)
            if part is None:
                prompt = f"{IVR_PROMPTS['did_not_understand'][lang]} {IVR_PROMPTS['ask_part'][lang]}"
                self._db.add_turn(sid, "assistant", prompt, {"stage": stage})
                return EngineReply(
                    session_id=sid,
                    stage=stage,
                    language=lang,
                    spoken_text=prompt,
                    options=self._options_for_stage(stage, lang),
                )
            state["plant_part"] = part
            state["answers"] = {}
            q = self._diagnosis.next_question(part, lang, {})
            if q is None:
                return self._escalate(sid, channel, lang, state, reason="no_questions_for_part")
            state["stage"] = "qa"
            state["current_question_id"] = q["id"]
            prompt = f"{q['text']} {IVR_PROMPTS['yes_no_hint'][lang]}"
            state["last_prompt"] = prompt
            self._save_state(sid, state)
            self._db.add_turn(sid, "assistant", prompt, {"stage": "qa", "question_id": q["id"]})
            return EngineReply(
                session_id=sid,
                stage="qa",
                language=lang,
                spoken_text=prompt,
                options=self._options_for_stage("qa", lang),
            )

        # Stage 3: Guided Yes/No Questions
        if stage == "qa":
            answer = self._match_yes_no(dtmf, norm)
            if answer is None:
                prompt = f"{IVR_PROMPTS['did_not_understand'][lang]} {state.get('last_prompt', '')}"
                self._db.add_turn(sid, "assistant", prompt, {"stage": stage})
                return EngineReply(
                    session_id=sid,
                    stage=stage,
                    language=lang,
                    spoken_text=prompt,
                    options=self._options_for_stage("qa", lang),
                )
            qid = state.get("current_question_id")
            answers = dict(state.get("answers", {}))
            if qid:
                answers[qid] = answer
            state["answers"] = answers
            part = state["plant_part"]

            next_q = self._diagnosis.next_question(part, lang, answers)
            if next_q is not None:
                state["current_question_id"] = next_q["id"]
                prompt = f"{next_q['text']} {IVR_PROMPTS['yes_no_hint'][lang]}"
                state["last_prompt"] = prompt
                self._save_state(sid, state)
                self._db.add_turn(sid, "assistant", prompt, {"stage": "qa", "question_id": next_q["id"]})
                return EngineReply(
                    session_id=sid,
                    stage="qa",
                    language=lang,
                    spoken_text=prompt,
                    options=self._options_for_stage("qa", lang),
                )

            # Done asking -> run safety-filtered diagnosis
            result = self._diagnosis.diagnose_from_answers(
                session_id=sid,
                plant_part=part,
                language=lang,
                answers=answers,
            )
            prompt = f"{result.full_spoken_script} {IVR_PROMPTS['after_result'][lang]}"
            state["stage"] = "result"
            state["last_prompt"] = prompt
            self._save_state(
                sid,
                state,
                entry_id=result.entry_id,
                condition_type=result.type,
                condition_name=result.name,
                urgency=result.urgency,
                confidence_tier=result.confidence_tier,
                status="completed",
            )
            self._db.add_turn(sid, "assistant", prompt, {"stage": "result", "entry_id": result.entry_id})
            if result.should_escalate:
                self._db.create_escalation(
                    session_id=sid,
                    channel=channel,
                    language=lang,
                    reason=result.escalation_reason or "auto_escalation",
                    urgency=result.urgency,
                    condition_name=result.name,
                )
            return EngineReply(
                session_id=sid,
                stage="result",
                language=lang,
                spoken_text=prompt,
                result=result,
                options=self._options_for_stage("result", lang),
            )

        # Stage 4: Post-result menu (1=new problem, 9=repeat, 0=expert)
        if stage == "result" and (dtmf == "1" or "new" in norm):
            state["stage"] = "choose_part"
            state["plant_part"] = None
            state["answers"] = {}
            state["current_question_id"] = None
            prompt = IVR_PROMPTS["ask_part"][lang]
            state["last_prompt"] = prompt
            self._save_state(sid, state)
            self._db.add_turn(sid, "assistant", prompt, {"stage": "choose_part"})
            return EngineReply(
                session_id=sid,
                stage="choose_part",
                language=lang,
                spoken_text=prompt,
                options=self._options_for_stage("choose_part", lang),
            )

        return self._escalate(sid, channel, lang, state, reason="post_result_fallback")

    def _escalate(
        self,
        sid: str,
        channel: ChannelType,
        lang: Language,
        state: dict[str, Any],
        reason: str,
    ) -> EngineReply:
        prompt = IVR_PROMPTS["escalate_transfer"][lang]
        state["stage"] = "escalated"
        state["last_prompt"] = prompt
        self._save_state(sid, state, status="escalated")
        sess = self._db.get_session(sid)
        self._db.create_escalation(
            session_id=sid,
            channel=channel,
            language=lang,
            reason=reason,
            urgency=sess["urgency"] if sess else None,
            condition_name=sess["condition_name"] if sess else None,
        )
        self._db.add_turn(sid, "assistant", prompt, {"stage": "escalated", "transfer": self._kcc_number})
        return EngineReply(
            session_id=sid,
            stage="escalated",
            language=lang,
            spoken_text=prompt,
            should_transfer=True,
            transfer_number=self._kcc_number,
        )

    def _match_part(self, dtmf: str | None, norm: str) -> PlantPart | None:
        if dtmf in DTMF_TO_PART:
            return DTMF_TO_PART[dtmf]
        for part, words in VOICE_PART_KEYWORDS.items():
            if any(w in norm for w in words):
                return part
        return None

    def _match_yes_no(self, dtmf: str | None, norm: str) -> str | None:
        if dtmf == "1":
            return "yes"
        if dtmf == "2":
            return "no"
        tokens = set(norm.replace(",", " ").replace(".", " ").split())
        if tokens & VOICE_YES_WORDS:
            return "yes"
        if tokens & VOICE_NO_WORDS:
            return "no"
        return None

    def _options_for_stage(self, stage: str, lang: Language) -> list[dict[str, str]]:
        if stage == "choose_language":
            return [
                {"dtmf": "1", "label": "తెలుగు"},
                {"dtmf": "2", "label": "हिन्दी"},
                {"dtmf": "3", "label": "English"},
                {"dtmf": "0", "label": "Expert"},
            ]
        if stage == "choose_part":
            return [
                {"dtmf": "1", "label": "Leaf"},
                {"dtmf": "2", "label": "Stem"},
                {"dtmf": "3", "label": "Root"},
                {"dtmf": "4", "label": "Boll"},
                {"dtmf": "5", "label": "Seed"},
                {"dtmf": "6", "label": "Seedling"},
                {"dtmf": "0", "label": "Expert"},
            ]
        if stage == "qa":
            return [
                {"dtmf": "1", "label": "Yes"},
                {"dtmf": "2", "label": "No"},
                {"dtmf": "9", "label": "Repeat"},
                {"dtmf": "0", "label": "Expert"},
            ]
        return [
            {"dtmf": "1", "label": "New"},
            {"dtmf": "9", "label": "Repeat"},
            {"dtmf": "0", "label": f"KCC {self._kcc_number}"},
        ]
