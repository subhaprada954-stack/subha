from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

Language = Literal["te", "hi", "en"]
ConditionType = Literal["disease", "pest"]
UrgencyLevel = Literal["green", "yellow", "red"]
ConfidenceTier = Literal["high", "medium", "low"]
PlantPart = Literal["leaf", "stem", "root", "boll", "seed", "seedling"]
Stage = Literal["seed", "seedling", "vegetative", "flowering_boll"]
ChannelType = Literal["web_voice", "web_photo", "phone_sim", "twilio", "exotel"]
EscalationStatus = Literal["open", "in_progress", "resolved"]


class LocalizedText(BaseModel):
    te: str
    hi: str
    en: str

    def for_lang(self, lang: Language) -> str:
        return getattr(self, lang, self.en) or self.en


class SymptomQuestion(BaseModel):
    id: str
    text: LocalizedText
    image_url: str = "/images/part_leaf.png"
    weight: float = Field(default=1.0, ge=0.1, le=5.0)


class ActionStep(BaseModel):
    step_number: int
    image_url: str
    is_safety_step: bool = False
    spoken_text: LocalizedText


class TreatmentOption(BaseModel):
    id: str
    name: LocalizedText
    category: Literal["cultural", "biological", "chemical"]
    is_chemical: bool = False
    dosage: str | None = None
    needs_expert_review: bool = True
    source_note: str = "Knowledge base entry — verify with agricultural officer"
    spoken_text: LocalizedText


class KnowledgeBaseEntry(BaseModel):
    id: str
    type: ConditionType
    stage: list[Stage]
    plant_parts: list[PlantPart]
    urgency: UrgencyLevel
    photo_url: str
    symptom_clue_photo_url: str
    name: LocalizedText
    short_summary: LocalizedText
    visual_keywords: list[str] = Field(default_factory=list)
    symptom_questions: list[SymptomQuestion] = Field(default_factory=list)
    action_steps: list[ActionStep] = Field(default_factory=list)
    treatments: list[TreatmentOption] = Field(default_factory=list)
    escalate_when: list[str] = Field(default_factory=list)


class KnowledgeBaseDoc(BaseModel):
    version: str = "1.0.0"
    kcc_number: str = "1800-180-1551"
    updated_at: str
    safety_checklist: list[ActionStep] = Field(default_factory=list)
    entries: list[KnowledgeBaseEntry]


class SafeTreatmentView(BaseModel):
    id: str
    name: str
    category: Literal["cultural", "biological", "chemical"]
    is_chemical: bool
    dosage_display: str | None = None
    dosage_withheld_for_review: bool = False
    needs_expert_review: bool = False
    spoken_text: str
    expert_review_prompt: str | None = None


class SafeDiagnosisResult(BaseModel):
    session_id: str
    entry_id: str | None = None
    type: ConditionType | None = None
    name: str
    summary: str
    urgency: UrgencyLevel
    confidence_tier: ConfidenceTier
    confidence_spoken: str
    photo_url: str
    plant_part: PlantPart | None = None
    needs_another_photo: bool = False
    should_escalate: bool = False
    escalation_reason: str | None = None
    requires_safety_warning: bool = False
    action_steps: list[dict[str, Any]] = Field(default_factory=list)
    treatments: list[SafeTreatmentView] = Field(default_factory=list)
    safety_checklist: list[dict[str, Any]] = Field(default_factory=list)
    full_spoken_script: str
    kcc_number: str = "1800-180-1551"
    mode: Literal["mock", "live"] = "mock"
    redacted_dosage_count: int = 0


class QAStartRequest(BaseModel):
    language: Language = "en"
    plant_part: PlantPart
    channel: ChannelType = "web_voice"
    session_id: str | None = None


class QAAnswerRequest(BaseModel):
    session_id: str
    language: Language = "en"
    plant_part: PlantPart
    question_id: str
    answer: Literal["yes", "no", "skip"]
    answers_so_far: dict[str, Literal["yes", "no", "skip"]] = Field(default_factory=dict)


class EscalationLogRequest(BaseModel):
    session_id: str
    reason: str = "farmer_tapped_kcc"
    language: Language = "en"
    channel: ChannelType = "web_voice"


class EscalationUpdateRequest(BaseModel):
    status: EscalationStatus
    notes: str = ""


class SpeechTTSRequest(BaseModel):
    text: str
    language: Language = "en"


class CallSimStartRequest(BaseModel):
    channel: Literal["phone_sim"] = "phone_sim"
    caller_number: str = "+91-90000-00000"


class CallSimTurnRequest(BaseModel):
    session_id: str
    dtmf: str | None = None
    speech_text: str | None = None
