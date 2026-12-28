from __future__ import annotations

from typing import Literal

from ..schemas import (
    ConfidenceTier,
    KnowledgeBaseDoc,
    KnowledgeBaseEntry,
    Language,
    PlantPart,
    SafeDiagnosisResult,
    SafeTreatmentView,
)
from .i18n_prompts import (
    CONFIDENCE_SPOKEN,
    DOSAGE_WITHHELD_PROMPT,
    SAFETY_INTRO,
    TYPE_SPOKEN,
    UNKNOWN_RESULT_NAME,
    UNKNOWN_RESULT_SUMMARY,
    URGENCY_SPOKEN,
)


def build_safe_result(
    *,
    session_id: str,
    kb_doc: KnowledgeBaseDoc,
    entry: KnowledgeBaseEntry | None,
    confidence_tier: ConfidenceTier,
    language: Language,
    plant_part: PlantPart | None = None,
    mode: Literal["mock", "live"] = "mock",
    kcc_number: str = "1800-180-1551",
) -> SafeDiagnosisResult:
    """
    Deterministic safety guardrail.

    EVERY diagnosis (Gemini Vision, Q&A scorer, mock mode, phone simulator,
    Twilio/Exotel webhooks) MUST pass through this function.

    Guarantees:
    1. Only KB-approved entries, actions, and treatments are ever emitted.
    2. Dosages marked `needs_expert_review=True` are strictly redacted and
       NEVER included in spoken scripts or dosage display fields.
    3. Chemical treatments always trigger the pictorial + spoken safety checklist.
    4. Low confidence always asks for another photo and flags escalation.
    """
    safety_checklist = [
        {
            "step_number": step.step_number,
            "image_url": step.image_url,
            "spoken_text": step.spoken_text.for_lang(language),
        }
        for step in kb_doc.safety_checklist
    ]

    if entry is None or confidence_tier == "low":
        name = (
            entry.name.for_lang(language)
            if entry is not None
            else UNKNOWN_RESULT_NAME[language]
        )
        summary = UNKNOWN_RESULT_SUMMARY[language]
        spoken_parts = [
            CONFIDENCE_SPOKEN["low"][language],
            summary,
        ]
        photo = entry.photo_url if entry is not None else "/images/part_leaf.png"
        return SafeDiagnosisResult(
            session_id=session_id,
            entry_id=entry.id if entry is not None else None,
            type=entry.type if entry is not None else None,
            name=name,
            summary=summary,
            urgency="yellow" if entry is None else entry.urgency,
            confidence_tier="low",
            confidence_spoken=CONFIDENCE_SPOKEN["low"][language],
            photo_url=photo,
            plant_part=plant_part,
            needs_another_photo=True,
            should_escalate=True,
            escalation_reason="low_confidence",
            requires_safety_warning=False,
            action_steps=[
                {
                    "step_number": 1,
                    "image_url": "/images/step_photo.png",
                    "is_safety_step": False,
                    "spoken_text": summary,
                }
            ],
            treatments=[],
            safety_checklist=[],
            full_spoken_script=" ".join(spoken_parts),
            kcc_number=kcc_number,
            mode=mode,
            redacted_dosage_count=0,
        )

    safe_treatments: list[SafeTreatmentView] = []
    requires_safety = False
    redacted_count = 0
    needs_review_triggered = False

    for t in entry.treatments:
        if t.is_chemical:
            requires_safety = True

        # Strictly suppress any dosage flagged needs_expert_review (or missing).
        if t.needs_expert_review:
            redacted_count += 1
            needs_review_triggered = True
            review_prompt = DOSAGE_WITHHELD_PROMPT[language]
            # Strip any accidental numeric dosage text from spoken_text by falling back
            # to a safe KB name + expert review prompt when dosage is withheld.
            safe_spoken = f"{t.name.for_lang(language)}. {review_prompt}"
            safe_treatments.append(
                SafeTreatmentView(
                    id=t.id,
                    name=t.name.for_lang(language),
                    category=t.category,
                    is_chemical=t.is_chemical,
                    dosage_display=None,
                    dosage_withheld_for_review=True,
                    needs_expert_review=True,
                    spoken_text=safe_spoken,
                    expert_review_prompt=review_prompt,
                )
            )
        else:
            safe_treatments.append(
                SafeTreatmentView(
                    id=t.id,
                    name=t.name.for_lang(language),
                    category=t.category,
                    is_chemical=t.is_chemical,
                    dosage_display=t.dosage,
                    dosage_withheld_for_review=False,
                    needs_expert_review=False,
                    spoken_text=t.spoken_text.for_lang(language),
                    expert_review_prompt=None,
                )
            )

    action_steps = [
        {
            "step_number": step.step_number,
            "image_url": step.image_url,
            "is_safety_step": step.is_safety_step,
            "spoken_text": step.spoken_text.for_lang(language),
        }
        for step in sorted(entry.action_steps, key=lambda s: s.step_number)
    ]

    should_escalate = entry.urgency == "red" or needs_review_triggered
    escalation_reason: str | None = None
    if entry.urgency == "red":
        escalation_reason = "high_urgency"
    elif needs_review_triggered:
        escalation_reason = "needs_expert_review_dosage"

    spoken_parts = [
        TYPE_SPOKEN[entry.type][language],
        entry.name.for_lang(language) + ".",
        CONFIDENCE_SPOKEN[confidence_tier][language],
        URGENCY_SPOKEN[entry.urgency][language],
        entry.short_summary.for_lang(language),
    ]
    for step in action_steps:
        spoken_parts.append(step["spoken_text"])
    if needs_review_triggered:
        spoken_parts.append(DOSAGE_WITHHELD_PROMPT[language])
    if requires_safety:
        spoken_parts.append(SAFETY_INTRO[language])

    return SafeDiagnosisResult(
        session_id=session_id,
        entry_id=entry.id,
        type=entry.type,
        name=entry.name.for_lang(language),
        summary=entry.short_summary.for_lang(language),
        urgency=entry.urgency,
        confidence_tier=confidence_tier,
        confidence_spoken=CONFIDENCE_SPOKEN[confidence_tier][language],
        photo_url=entry.photo_url,
        plant_part=plant_part or (entry.plant_parts[0] if entry.plant_parts else None),
        needs_another_photo=(confidence_tier == "medium" and entry.urgency == "red"),
        should_escalate=should_escalate,
        escalation_reason=escalation_reason,
        requires_safety_warning=requires_safety,
        action_steps=action_steps,
        treatments=safe_treatments,
        safety_checklist=safety_checklist if requires_safety else [],
        full_spoken_script=" ".join(spoken_parts),
        kcc_number=kcc_number,
        mode=mode,
        redacted_dosage_count=redacted_count,
    )
