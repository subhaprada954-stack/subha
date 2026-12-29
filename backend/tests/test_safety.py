from __future__ import annotations

from pathlib import Path

from app.services.kb_service import KnowledgeBaseService
from app.services.safety import build_safe_result

KB_PATH = Path(__file__).resolve().parents[1] / "app" / "data" / "knowledge_base.json"


def test_knowledge_base_has_diseases_and_pests_separated() -> None:
    kb = KnowledgeBaseService(KB_PATH)
    entries = kb.list_entries()
    diseases = kb.list_entries(condition_type="disease")
    pests = kb.list_entries(condition_type="pest")

    assert len(entries) == 14
    assert len(diseases) == 9
    assert len(pests) == 5
    assert all(e.type == "disease" for e in diseases)
    assert all(e.type == "pest" for e in pests)

    # All 6 plant parts covered
    covered_parts = {p for e in entries for p in e.plant_parts}
    assert covered_parts == {"leaf", "stem", "root", "boll", "seed", "seedling"}

    # Seed, seedling, and crop stages covered
    covered_stages = {s for e in entries for s in e.stage}
    assert {"seed", "seedling", "vegetative", "flowering_boll"}.issubset(covered_stages)


def test_needs_expert_review_dosages_are_never_spoken_or_exposed() -> None:
    kb = KnowledgeBaseService(KB_PATH)
    doc = kb.get_doc()
    entry = kb.get_entry("pink_bollworm")
    assert entry is not None

    for lang in ("te", "hi", "en"):
        result = build_safe_result(
            session_id="test-session-1",
            kb_doc=doc,
            entry=entry,
            confidence_tier="high",
            language=lang,
            plant_part="boll",
            mode="mock",
        )
        assert result.redacted_dosage_count >= 1
        assert result.requires_safety_warning is True
        assert len(result.safety_checklist) == 6
        assert "EXPERT_REVIEW_REQUIRED" not in result.full_spoken_script
        assert "1800-180-1551" in result.full_spoken_script
        for tr in result.treatments:
            if tr.needs_expert_review:
                assert tr.dosage_display is None
                assert tr.dosage_withheld_for_review is True
                assert "EXPERT_REVIEW_REQUIRED" not in tr.spoken_text


def test_low_confidence_prompts_another_photo_and_escalates() -> None:
    kb = KnowledgeBaseService(KB_PATH)
    doc = kb.get_doc()
    entry = kb.get_entry("bacterial_blight")
    result = build_safe_result(
        session_id="test-low",
        kb_doc=doc,
        entry=entry,
        confidence_tier="low",
        language="en",
        plant_part="leaf",
        mode="mock",
    )
    assert result.needs_another_photo is True
    assert result.should_escalate is True
    assert result.escalation_reason == "low_confidence"
    assert result.treatments == []


def test_all_kb_entries_never_leak_unreviewed_dosages_in_any_language() -> None:
    kb = KnowledgeBaseService(KB_PATH)
    doc = kb.get_doc()

    for entry in doc.entries:
        unreviewed_dosages = [
            t.dosage
            for t in entry.treatments
            if t.needs_expert_review and t.dosage and t.dosage.strip()
        ]
        for lang in ("te", "hi", "en"):
            result = build_safe_result(
                session_id=f"audit-{entry.id}-{lang}",
                kb_doc=doc,
                entry=entry,
                confidence_tier="high",
                language=lang,
                plant_part=entry.plant_parts[0],
                mode="mock",
            )
            assert "EXPERT_REVIEW_REQUIRED" not in result.full_spoken_script
            for bad_dose in unreviewed_dosages:
                assert bad_dose not in result.full_spoken_script
            for tr in result.treatments:
                if tr.needs_expert_review:
                    assert tr.dosage_display is None
                    assert tr.dosage_withheld_for_review is True
            if any(t.is_chemical for t in entry.treatments):
                assert result.requires_safety_warning is True
                assert len(result.safety_checklist) == 6
