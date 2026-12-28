from __future__ import annotations

import json
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..schemas import KnowledgeBaseDoc, KnowledgeBaseEntry, PlantPart


class KnowledgeBaseService:
    """Thread-safe loader, validator, and editor for knowledge_base.json."""

    def __init__(self, kb_path: Path) -> None:
        self._path = kb_path
        self._lock = threading.RLock()
        self._doc: KnowledgeBaseDoc | None = None
        self.reload()

    @property
    def path(self) -> Path:
        return self._path

    def reload(self) -> KnowledgeBaseDoc:
        with self._lock:
            raw = json.loads(self._path.read_text(encoding="utf-8"))
            self._doc = KnowledgeBaseDoc.model_validate(raw)
            return self._doc

    def get_doc(self) -> KnowledgeBaseDoc:
        with self._lock:
            if self._doc is None:
                return self.reload()
            return self._doc

    def list_entries(
        self,
        plant_part: PlantPart | None = None,
        condition_type: str | None = None,
    ) -> list[KnowledgeBaseEntry]:
        entries = self.get_doc().entries
        if plant_part is not None:
            entries = [e for e in entries if plant_part in e.plant_parts]
        if condition_type in {"disease", "pest"}:
            entries = [e for e in entries if e.type == condition_type]
        return entries

    def get_entry(self, entry_id: str) -> KnowledgeBaseEntry | None:
        for entry in self.get_doc().entries:
            if entry.id == entry_id:
                return entry
        return None

    def get_summary_catalog(self) -> list[dict[str, Any]]:
        """Compact catalog passed to Gemini Vision so it can only choose valid KB IDs."""
        return [
            {
                "id": e.id,
                "type": e.type,
                "name_en": e.name.en,
                "plant_parts": e.plant_parts,
                "stage": e.stage,
                "visual_keywords": e.visual_keywords,
            }
            for e in self.get_doc().entries
        ]

    def save_doc(self, payload: dict[str, Any]) -> KnowledgeBaseDoc:
        with self._lock:
            payload = dict(payload)
            payload["updated_at"] = datetime.now(timezone.utc).isoformat()
            validated = KnowledgeBaseDoc.model_validate(payload)
            # Ensure unique entry IDs
            seen_ids: set[str] = set()
            for entry in validated.entries:
                if entry.id in seen_ids:
                    raise ValueError(f"Duplicate knowledge base entry id: {entry.id}")
                seen_ids.add(entry.id)

            self._path.parent.mkdir(parents=True, exist_ok=True)
            tmp_path = self._path.with_suffix(".tmp.json")
            tmp_path.write_text(
                json.dumps(validated.model_dump(), ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            tmp_path.replace(self._path)
            self._doc = validated
            return validated

    def update_entry(self, entry_id: str, entry_payload: dict[str, Any]) -> KnowledgeBaseDoc:
        with self._lock:
            doc = self.get_doc().model_dump()
            updated = False
            for idx, existing in enumerate(doc["entries"]):
                if existing["id"] == entry_id:
                    entry_payload = dict(entry_payload)
                    entry_payload["id"] = entry_id
                    doc["entries"][idx] = entry_payload
                    updated = True
                    break
            if not updated:
                raise KeyError(f"Knowledge base entry not found: {entry_id}")
            return self.save_doc(doc)
