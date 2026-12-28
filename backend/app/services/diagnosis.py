from __future__ import annotations

import json
import re
from io import BytesIO
from typing import Any

from PIL import Image, ImageStat

from ..config import Settings
from ..schemas import ConfidenceTier, KnowledgeBaseEntry, Language, PlantPart, SafeDiagnosisResult
from .kb_service import KnowledgeBaseService
from .safety import build_safe_result

# Deterministic filename hints so sample demo photos work predictably in mock mode.
MOCK_FILENAME_HINTS: list[tuple[tuple[str, ...], str, ConfidenceTier]] = [
    (("pink", "bollworm", "pbw"), "pink_bollworm", "high"),
    (("american", "helicoverpa", "abw", "caterpillar"), "american_bollworm", "high"),
    (("whitefly", "white_fly"), "whitefly", "high"),
    (("aphid", "jassid", "sucking"), "aphids_jassids", "high"),
    (("thrip",), "thrips", "medium"),
    (("bacterial", "angular", "blight_leaf"), "bacterial_blight", "high"),
    (("alternaria", "target", "spot"), "alternaria_leaf_spot", "high"),
    (("grey", "mildew", "dahiya"), "grey_mildew", "high"),
    (("curl", "clcud", "virus"), "cotton_leaf_curl", "high"),
    (("fusarium", "wilt"), "fusarium_wilt", "high"),
    (("root_rot", "root"), "root_rot", "high"),
    (("boll_rot",), "boll_rot", "high"),
    (("seed_rot", "damping", "seed"), "seed_rot_damping_off", "high"),
    (("seedling",), "seedling_blight", "medium"),
    (("blur", "unclear", "dark", "unknown"), "", "low"),
]


class DiagnosisService:
    """Handles guided Yes/No Q&A diagnosis and Gemini Vision (with zero-key mock mode)."""

    def __init__(self, settings: Settings, kb: KnowledgeBaseService) -> None:
        self._settings = settings
        self._kb = kb

    def get_questions_for_part(
        self, plant_part: PlantPart, language: Language
    ) -> list[dict[str, Any]]:
        """Collect distinct short yes/no questions for a given plant part."""
        entries = self._kb.list_entries(plant_part=plant_part)
        seen: set[str] = set()
        questions: list[dict[str, Any]] = []
        for entry in entries:
            for q in entry.symptom_questions:
                if q.id in seen:
                    continue
                seen.add(q.id)
                questions.append(
                    {
                        "id": q.id,
                        "text": q.text.for_lang(language),
                        "image_url": q.image_url,
                        "entry_id": entry.id,
                        "weight": q.weight,
                    }
                )
        return questions

    def next_question(
        self,
        plant_part: PlantPart,
        language: Language,
        answers_so_far: dict[str, str],
        max_questions: int = 4,
    ) -> dict[str, Any] | None:
        """Pick the next unasked short question, prioritizing high-weight discriminators."""
        if len(answers_so_far) >= max_questions:
            return None
        entries = self._kb.list_entries(plant_part=plant_part)
        if not entries:
            return None

        # Rank candidate entries by current answers
        scored = self._score_entries(entries, answers_so_far)
        top_score = scored[0][1] if scored else 0.0
        # Stop early once one condition clearly leads after at least 2 answers
        if len(answers_so_far) >= 2 and top_score >= 2.0:
            second = scored[1][1] if len(scored) > 1 else 0.0
            if top_score - second >= 1.5:
                return None

        for entry, _score in scored:
            for q in sorted(entry.symptom_questions, key=lambda x: -x.weight):
                if q.id not in answers_so_far:
                    return {
                        "id": q.id,
                        "text": q.text.for_lang(language),
                        "image_url": q.image_url,
                        "entry_id": entry.id,
                        "step": len(answers_so_far) + 1,
                        "max_steps": min(max_questions, len(self.get_questions_for_part(plant_part, language))),
                    }
        return None

    def _score_entries(
        self, entries: list[KnowledgeBaseEntry], answers: dict[str, str]
    ) -> list[tuple[KnowledgeBaseEntry, float]]:
        ranked: list[tuple[KnowledgeBaseEntry, float]] = []
        for entry in entries:
            score = 0.0
            for q in entry.symptom_questions:
                ans = answers.get(q.id)
                if ans == "yes":
                    score += q.weight
                elif ans == "no":
                    score -= q.weight * 0.65
            ranked.append((entry, score))
        ranked.sort(key=lambda item: item[1], reverse=True)
        return ranked

    def diagnose_from_answers(
        self,
        *,
        session_id: str,
        plant_part: PlantPart,
        language: Language,
        answers: dict[str, str],
    ) -> SafeDiagnosisResult:
        entries = self._kb.list_entries(plant_part=plant_part)
        ranked = self._score_entries(entries, answers)
        if not ranked:
            return build_safe_result(
                session_id=session_id,
                kb_doc=self._kb.get_doc(),
                entry=None,
                confidence_tier="low",
                language=language,
                plant_part=plant_part,
                mode="live" if self._settings.is_live_gemini else "mock",
                kcc_number=self._settings.kcc_number,
            )

        best_entry, best_score = ranked[0]
        second_score = ranked[1][1] if len(ranked) > 1 else 0.0
        yes_count = sum(1 for v in answers.values() if v == "yes")

        if yes_count == 0 or best_score <= 0.4:
            confidence: ConfidenceTier = "low"
        elif best_score >= 2.0 and (best_score - second_score) >= 0.8:
            confidence = "high"
        else:
            confidence = "medium"

        return build_safe_result(
            session_id=session_id,
            kb_doc=self._kb.get_doc(),
            entry=best_entry,
            confidence_tier=confidence,
            language=language,
            plant_part=plant_part,
            mode="live" if self._settings.is_live_gemini else "mock",
            kcc_number=self._settings.kcc_number,
        )

    def analyze_photo(
        self,
        *,
        session_id: str,
        image_bytes: bytes,
        filename: str,
        content_type: str,
        language: Language,
        plant_part: PlantPart | None = None,
    ) -> SafeDiagnosisResult:
        if self._settings.is_live_gemini:
            entry_id, confidence = self._call_gemini_vision(image_bytes, content_type, plant_part)
            mode: str = "live"
        else:
            entry_id, confidence = self._mock_vision_match(image_bytes, filename, plant_part)
            mode = "mock"

        entry = self._kb.get_entry(entry_id) if entry_id else None
        if entry is None:
            confidence = "low"

        return build_safe_result(
            session_id=session_id,
            kb_doc=self._kb.get_doc(),
            entry=entry,
            confidence_tier=confidence,
            language=language,
            plant_part=plant_part,
            mode="live" if mode == "live" else "mock",
            kcc_number=self._settings.kcc_number,
        )

    def _call_gemini_vision(
        self,
        image_bytes: bytes,
        content_type: str,
        plant_part: PlantPart | None,
    ) -> tuple[str | None, ConfidenceTier]:
        """
        Calls Gemini Vision strictly constrained to return an allowed KB entry_id
        and confidence_tier. Gemini is NEVER asked for chemical names or dosages.
        """
        from google import genai
        from google.genai import types

        catalog = self._kb.get_summary_catalog()
        valid_ids = {item["id"] for item in catalog}

        prompt = (
            "You are a cotton crop triage classifier.\n"
            "Look at the attached photo and pick the SINGLE best matching condition ONLY "
            "from the allowed catalog JSON below.\n"
            "Do NOT invent diseases, chemical names, treatments, or dosages.\n"
            "If the image is blurry, too dark, not a cotton plant, or unclear, return "
            'entry_id: null and confidence_tier: "low".\n'
            f"Farmer selected plant part hint: {plant_part or 'unknown'}.\n"
            f"Allowed catalog:\n{json.dumps(catalog, ensure_ascii=False)}\n\n"
            'Respond strictly as JSON: {"entry_id": "<id or null>", "confidence_tier": "high|medium|low"}'
        )

        client = genai.Client(api_key=self._settings.gemini_api_key)
        response = client.models.generate_content(
            model=self._settings.gemini_model,
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type=content_type or "image/jpeg"),
                prompt,
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.1,
            ),
        )
        raw_text = (response.text or "").strip()
        match = re.search(r"\{.*\}", raw_text, re.DOTALL)
        if not match:
            return None, "low"
        parsed = json.loads(match.group(0))
        entry_id = parsed.get("entry_id")
        confidence = str(parsed.get("confidence_tier", "low")).lower()
        if confidence not in {"high", "medium", "low"}:
            confidence = "low"
        if entry_id not in valid_ids:
            return None, "low"
        return str(entry_id), confidence  # type: ignore[return-value]

    def _mock_vision_match(
        self,
        image_bytes: bytes,
        filename: str,
        plant_part: PlantPart | None,
    ) -> tuple[str | None, ConfidenceTier]:
        lower_name = (filename or "").lower()
        for keywords, entry_id, conf in MOCK_FILENAME_HINTS:
            if any(k in lower_name for k in keywords):
                return (entry_id or None), conf

        # Basic quality check for real photos in mock mode: reject very dark/flat images as low confidence
        try:
            with Image.open(BytesIO(image_bytes)) as img:
                rgb = img.convert("RGB").resize((64, 64))
                stat = ImageStat.Stat(rgb)
                mean_r, mean_g, mean_b = stat.mean
                std_avg = sum(stat.stddev) / 3.0
                brightness = (mean_r + mean_g + mean_b) / 3.0
                if brightness < 25 or std_avg < 10:
                    return None, "low"
                if plant_part == "boll":
                    return "pink_bollworm", "medium"
                if plant_part == "root":
                    return "root_rot", "medium"
                if plant_part == "stem":
                    return "fusarium_wilt", "medium"
                if plant_part == "seed":
                    return "seed_rot_damping_off", "medium"
                if plant_part == "seedling":
                    return "seedling_blight", "medium"
                # Simple green/brown/white cue for leaf photos
                if mean_r > mean_g * 1.05:
                    return "bacterial_blight", "medium"
                if brightness > 195:
                    return "grey_mildew", "medium"
                return "alternaria_leaf_spot", "medium"
        except Exception:
            return None, "low"
