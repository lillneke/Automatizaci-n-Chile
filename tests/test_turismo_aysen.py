from __future__ import annotations

import hashlib
import hmac
import json

from fastapi.testclient import TestClient

from api.server import app
from api.turismo_aysen import should_escalate_to_human

client = TestClient(app)


def test_demo_page_public_html():
    r = client.get("/demo")
    assert r.status_code == 200
    assert "Patagonia Aysén" in r.text


def test_leads_requires_api_key():
    r = client.get("/leads")
    assert r.status_code == 401


def test_guardrail_escalates_human_and_complaints():
    assert should_escalate_to_human("Quiero hablar con un humano por favor")
    assert should_escalate_to_human("Tengo un reclamo con la cabaña")
    assert should_escalate_to_human("Dame una rebaja especial")
    assert not should_escalate_to_human("Hola, cuánto cuesta la cabaña para 2 personas en enero?")


def test_whatsapp_verify_and_signature(monkeypatch, tmp_path):
    monkeypatch.setenv("LEADS_DB_PATH", str(tmp_path / "test.db"))
    monkeypatch.setenv("WHATSAPP_VERIFY_TOKEN", "patagonia_verify_123")
    monkeypatch.setenv("WHATSAPP_APP_SECRET", "meta_secret_xyz")

    ok = client.get("/webhooks/whatsapp", params={"hub.mode": "subscribe", "hub.verify_token": "patagonia_verify_123", "hub.challenge": "999"})
    assert ok.status_code == 200 and ok.text == "999"

    bad = client.post("/webhooks/whatsapp", content=b"{}", headers={"X-Hub-Signature-256": "sha256=bad"})
    assert bad.status_code == 401

    body = json.dumps({"entry": []}).encode()
    sig = "sha256=" + hmac.new(b"meta_secret_xyz", body, hashlib.sha256).hexdigest()
    good = client.post("/webhooks/whatsapp", content=body, headers={"X-Hub-Signature-256": sig})
    assert good.status_code == 200
