from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.main import create_app


def test_call_simulator_full_flow_and_escalation(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("DEMO_MOCK_MODE", "true")
    monkeypatch.setenv("SQLITE_DB_PATH", str(tmp_path / "sim.db"))
    client = TestClient(create_app())

    start = client.post("/api/call-sim/start", json={"caller_number": "+91-99999-00001"})
    assert start.status_code == 200
    sid = start.json()["session_id"]
    assert start.json()["stage"] == "choose_language"

    # Press 1 for Telugu
    r1 = client.post("/api/call-sim/turn", json={"session_id": sid, "dtmf": "1"})
    assert r1.status_code == 200
    assert r1.json()["language"] == "te"
    assert r1.json()["stage"] == "choose_part"

    # Press 4 for Boll
    r2 = client.post("/api/call-sim/turn", json={"session_id": sid, "dtmf": "4"})
    assert r2.status_code == 200
    assert r2.json()["stage"] == "qa"

    # Press * to repeat the current question
    repeated = client.post("/api/call-sim/turn", json={"session_id": sid, "dtmf": "*"}).json()
    assert repeated["stage"] == "qa"
    assert repeated["spoken_text"] == r2.json()["spoken_text"]

    # Answer yes/yes/yes until result
    curr = r2.json()
    for _ in range(5):
        if curr["stage"] == "result":
            break
        curr = client.post("/api/call-sim/turn", json={"session_id": sid, "dtmf": "1"}).json()
    assert curr["stage"] == "result"
    assert curr["result"] is not None
    assert "EXPERT_REVIEW_REQUIRED" not in curr["spoken_text"]

    # Press 0 to transfer to human expert
    esc = client.post("/api/call-sim/turn", json={"session_id": sid, "dtmf": "0"}).json()
    assert esc["should_transfer"] is True
    assert esc["transfer_number"] == "1800-180-1551"


def test_twilio_twiml_webhook(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("DEMO_MOCK_MODE", "true")
    monkeypatch.setenv("SQLITE_DB_PATH", str(tmp_path / "tw.db"))
    client = TestClient(create_app())

    r = client.post("/webhooks/twilio/voice", data={"CallSid": "CA123", "From": "+911234567890"})
    assert r.status_code == 200
    assert "application/xml" in r.headers["content-type"]
    assert "<Gather" in r.text
    assert "Cotton Sahayak" in r.text

    r2 = client.post("/webhooks/twilio/gather", data={"CallSid": "CA123", "Digits": "0"})
    assert r2.status_code == 200
    assert "<Dial>18001801551</Dial>" in r2.text


def test_exotel_json_webhook(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("DEMO_MOCK_MODE", "true")
    monkeypatch.setenv("SQLITE_DB_PATH", str(tmp_path / "ex.db"))
    client = TestClient(create_app())

    r = client.post("/webhooks/exotel/voice", data={"CallSid": "EX123", "CallFrom": "+919876543210"})
    assert r.status_code == 200
    assert r.json()["provider"] == "exotel"
    assert r.json()["action"] == "gather"

    r2 = client.post("/webhooks/exotel/gather", data={"CallSid": "EX123", "digits": "2"})
    assert r2.status_code == 200
    assert r2.json()["language"] == "hi"
