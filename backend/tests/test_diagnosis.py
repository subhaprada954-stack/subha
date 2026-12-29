from __future__ import annotations

from io import BytesIO
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image

from app.main import create_app


def _make_image(color: tuple[int, int, int], fmt: str = "PNG") -> bytes:
    img = Image.new("RGB", (128, 128), color)
    # Add slight variation so quality heuristic sees non-flat image
    for x in range(0, 128, 4):
        for y in range(0, 128, 4):
            img.putpixel((x, y), (min(color[0] + 40, 255), max(color[1] - 20, 0), color[2]))
    buf = BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()


def test_health_and_kb_endpoints(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("DEMO_MOCK_MODE", "true")
    monkeypatch.setenv("SQLITE_DB_PATH", str(tmp_path / "test.db"))
    client = TestClient(create_app())

    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["mode"] == "mock"
    assert r.json()["kb_entries"] == 14

    r2 = client.get("/api/kb?condition_type=pest")
    assert r2.status_code == 200
    assert len(r2.json()["entries"]) == 5


def test_photo_diagnosis_and_staff_persistence(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("DEMO_MOCK_MODE", "true")
    monkeypatch.setenv("SQLITE_DB_PATH", str(tmp_path / "test.db"))
    client = TestClient(create_app())

    img = _make_image((40, 140, 60))
    res = client.post(
        "/api/diagnose/photo",
        data={"language": "te", "plant_part": "boll"},
        files={"photo": ("pink_bollworm_sample.png", img, "image/png")},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["entry_id"] == "pink_bollworm"
    assert body["type"] == "pest"
    assert body["urgency"] == "red"
    assert body["requires_safety_warning"] is True
    assert body["redacted_dosage_count"] >= 1
    assert "EXPERT_REVIEW_REQUIRED" not in body["full_spoken_script"]

    # Check staff dashboard sees session & auto-escalation
    stats = client.get("/api/staff/stats").json()
    assert stats["total_sessions"] == 1
    assert stats["open_escalations"] == 1
    assert stats["pest_count"] == 1


def test_qa_flow_end_to_end(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("DEMO_MOCK_MODE", "true")
    monkeypatch.setenv("SQLITE_DB_PATH", str(tmp_path / "test.db"))
    client = TestClient(create_app())

    start = client.post(
        "/api/diagnose/qa/start",
        json={"language": "hi", "plant_part": "boll"},
    )
    assert start.status_code == 200
    sid = start.json()["session_id"]
    answers = {}
    q = start.json()["question"]
    result = None

    for _ in range(6):
        ans_res = client.post(
            "/api/diagnose/qa/answer",
            json={
                "session_id": sid,
                "language": "hi",
                "plant_part": "boll",
                "question_id": q["id"],
                "answer": "yes",
                "answers_so_far": answers,
            },
        )
        assert ans_res.status_code == 200
        data = ans_res.json()
        answers = data["answers_so_far"]
        if data["done"]:
            result = data["result"]
            break
        q = data["question"]

    assert result is not None
    assert result["confidence_tier"] in {"high", "medium"}
    assert "1800-180-1551" in result["full_spoken_script"]


def test_dark_blurry_photo_returns_low_confidence_and_escalates(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setenv("DEMO_MOCK_MODE", "true")
    monkeypatch.setenv("SQLITE_DB_PATH", str(tmp_path / "dark.db"))
    client = TestClient(create_app())

    dark_img = Image.new("RGB", (64, 64), (5, 5, 5))
    buf = BytesIO()
    dark_img.save(buf, format="PNG")

    res = client.post(
        "/api/diagnose/photo",
        data={"language": "en", "plant_part": "leaf"},
        files={"photo": ("sample.png", buf.getvalue(), "image/png")},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["confidence_tier"] == "low"
    assert body["needs_another_photo"] is True
    assert body["should_escalate"] is True

    escalations = client.get("/api/staff/escalations").json()["escalations"]
    assert len(escalations) == 1
    assert escalations[0]["reason"] == "low_confidence"


def test_staff_escalation_update_and_kb_validation(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setenv("DEMO_MOCK_MODE", "true")
    monkeypatch.setenv("SQLITE_DB_PATH", str(tmp_path / "staff.db"))
    client = TestClient(create_app())

    esc = client.post(
        "/api/escalations",
        json={
            "session_id": "cs-staff-check",
            "reason": "farmer_tapped_kcc_button",
            "language": "te",
            "channel": "web_voice",
        },
    )
    assert esc.status_code == 200
    esc_id = esc.json()["escalation_id"]

    updated = client.patch(
        f"/api/staff/escalations/{esc_id}",
        json={"status": "resolved", "notes": "Called farmer back with advice."},
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == "resolved"
    assert updated.json()["notes"] == "Called farmer back with advice."

    # Invalid KB JSON must be rejected with 422
    bad_kb = client.put("/api/staff/kb", json={"invalid": True})
    assert bad_kb.status_code == 422
