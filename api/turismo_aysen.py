from __future__ import annotations

import hashlib
import hmac
import json
import os
import sqlite3
from datetime import datetime, timezone
from typing import Any, Callable

import httpx
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, PlainTextResponse
from pydantic import BaseModel, Field

from anthropic_client import ask_claude

HUMAN_TRIGGERS = (
    "humano", "agente", "dueño", "dueno", "persona real", "reclamo",
    "queja", "estafa", "demanda", "descuento especial", "rebaja",
    "speak to a human", "real person", "complaint", "refund",
)


def _db_path() -> str:
    return os.getenv("LEADS_DB_PATH", "/tmp/aysen_turismo.db")


def init_db() -> None:
    with sqlite3.connect(_db_path()) as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tenant_id TEXT NOT NULL,
                user_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )"""
        )
        conn.execute(
            """CREATE TABLE IF NOT EXISTS conversations (
                tenant_id TEXT NOT NULL,
                user_id TEXT NOT NULL,
                bot_pausado INTEGER NOT NULL DEFAULT 0,
                intencion TEXT NOT NULL DEFAULT 'consulta',
                updated_at TEXT NOT NULL,
                PRIMARY KEY (tenant_id, user_id)
            )"""
        )
        conn.execute(
            """CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tenant_id TEXT NOT NULL,
                user_id TEXT NOT NULL,
                canal TEXT NOT NULL,
                ultimo_mensaje TEXT NOT NULL,
                respuesta TEXT NOT NULL,
                intencion TEXT NOT NULL,
                bot_pausado INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )"""
        )
        conn.execute(
            """CREATE TABLE IF NOT EXISTS wa_seen (
                wamid TEXT PRIMARY KEY,
                created_at TEXT NOT NULL
            )"""
        )


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def is_bot_paused(tenant_id: str, user_id: str) -> bool:
    init_db()
    with sqlite3.connect(_db_path()) as conn:
        row = conn.execute(
            "SELECT bot_pausado FROM conversations WHERE tenant_id=? AND user_id=?",
            (tenant_id, user_id),
        ).fetchone()
    return bool(row and row[0])


def set_bot_paused(tenant_id: str, user_id: str, paused: bool, intencion: str = "manual") -> None:
    init_db()
    with sqlite3.connect(_db_path()) as conn:
        conn.execute(
            """INSERT INTO conversations (tenant_id, user_id, bot_pausado, intencion, updated_at)
               VALUES (?, ?, ?, ?, ?)
               ON CONFLICT(tenant_id, user_id)
               DO UPDATE SET bot_pausado=excluded.bot_pausado, intencion=excluded.intencion, updated_at=excluded.updated_at""",
            (tenant_id, user_id, 1 if paused else 0, intencion, _now()),
        )


def get_history(tenant_id: str, user_id: str, limit: int = 12) -> list[dict[str, str]]:
    init_db()
    with sqlite3.connect(_db_path()) as conn:
        rows = conn.execute(
            "SELECT role, content, created_at FROM messages WHERE tenant_id=? AND user_id=? ORDER BY id DESC LIMIT ?",
            (tenant_id, user_id, limit),
        ).fetchall()
    return [{"role": r[0], "content": r[1], "created_at": r[2]} for r in reversed(rows)]


def save_turn(
    tenant_id: str,
    user_id: str,
    user_msg: str,
    bot_reply: str,
    intencion: str,
    paused: bool,
    canal: str = "demo",
) -> None:
    init_db()
    now = _now()
    with sqlite3.connect(_db_path()) as conn:
        conn.execute(
            "INSERT INTO messages (tenant_id, user_id, role, content, created_at) VALUES (?, ?, 'user', ?, ?)",
            (tenant_id, user_id, user_msg, now),
        )
        conn.execute(
            "INSERT INTO messages (tenant_id, user_id, role, content, created_at) VALUES (?, ?, 'assistant', ?, ?)",
            (tenant_id, user_id, bot_reply, now),
        )
        conn.execute(
            """INSERT INTO conversations (tenant_id, user_id, bot_pausado, intencion, updated_at)
               VALUES (?, ?, ?, ?, ?)
               ON CONFLICT(tenant_id, user_id)
               DO UPDATE SET bot_pausado=excluded.bot_pausado, intencion=excluded.intencion, updated_at=excluded.updated_at""",
            (tenant_id, user_id, 1 if paused else 0, intencion, now),
        )
        conn.execute(
            """INSERT INTO leads (tenant_id, user_id, canal, ultimo_mensaje, respuesta, intencion, bot_pausado, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (tenant_id, user_id, canal, user_msg, bot_reply, intencion, 1 if paused else 0, now),
        )


def should_escalate_to_human(message: str) -> bool:
    low = message.lower()
    return any(trigger in low for trigger in HUMAN_TRIGGERS)


def _format_prompt_with_history(history: list[dict[str, str]], new_message: str) -> str:
    if not history:
        return new_message
    lines = ["Historial reciente de esta conversación (mantén coherencia y memoria):"]
    for turn in history[-10:]:
        who = "Turista" if turn["role"] == "user" else "Asesor"
        lines.append(f"{who}: {turn['content']}")
    lines.append(f"Turista (mensaje actual): {new_message}")
    return "\n".join(lines)


class ChatRequest(BaseModel):
    tenant_id: str = Field(default="aysen_alojamiento_demo")
    user_id: str = Field(default="turista_demo", min_length=1, max_length=80)
    message: str = Field(..., min_length=1, max_length=2000)
    canal: str = Field(default="demo")


class PauseRequest(BaseModel):
    paused: bool


def _verify_meta_signature(raw_body: bytes, signature_header: str | None) -> bool:
    secret = os.getenv("WHATSAPP_APP_SECRET", "")
    if not secret:
        return True
    if not signature_header or not signature_header.startswith("sha256="):
        return False
    expected = "sha256=" + hmac.new(secret.encode(), raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature_header)


def _mark_wamid_seen(wamid: str) -> bool:
    init_db()
    with sqlite3.connect(_db_path()) as conn:
        cur = conn.execute("INSERT OR IGNORE INTO wa_seen (wamid, created_at) VALUES (?, ?)", (wamid, _now()))
        return cur.rowcount == 1


def _send_whatsapp_text(to_phone: str, text: str) -> None:
    token = os.getenv("WHATSAPP_ACCESS_TOKEN", "")
    phone_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID", "")
    if not token or not phone_id:
        return
    url = f"https://graph.facebook.com/v21.0/{phone_id}/messages"
    httpx.post(
        url,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json={"messaging_product": "whatsapp", "to": to_phone, "type": "text", "text": {"body": text}},
        timeout=15.0,
    )


from api.demo_ui import DEMO_HTML


def create_turismo_router(
    verify_api_key: Callable[..., Any],
    get_active_tenant: Callable[[str], Any],
) -> APIRouter:
    router = APIRouter()
    init_db()

    @router.get("/", response_class=HTMLResponse)
    @router.get("/demo", response_class=HTMLResponse)
    async def demo_ui() -> str:
        return DEMO_HTML

    @router.post("/chat", dependencies=[Depends(verify_api_key)])
    def chat_endpoint(body: ChatRequest) -> dict[str, Any]:
        tenant = get_active_tenant(body.tenant_id)
        if is_bot_paused(body.tenant_id, body.user_id):
            return {
                "reply": "Un encargado del equipo está atendiendo tu conversación personalmente. Te responderemos en breve.",
                "intencion": "pausado_humano",
                "bot_pausado": True,
                "tenant_id": body.tenant_id,
            }
        if should_escalate_to_human(body.message):
            reply = "Entendido, derivo tu consulta de inmediato al encargado para atenderte personalmente. 🙌"
            save_turn(body.tenant_id, body.user_id, body.message, reply, "solicita_humano", True, body.canal)
            return {
                "reply": reply,
                "intencion": "solicita_humano",
                "bot_pausado": True,
                "tenant_id": body.tenant_id,
            }

        history = get_history(body.tenant_id, body.user_id, limit=12)
        prompt = _format_prompt_with_history(history, body.message)
        result = ask_claude(
            prompt=prompt,
            system=tenant.system_prompt,
            tier=tenant.default_tier,
            tenant_id=body.tenant_id,
            max_tokens=tenant.max_tokens,
            use_cache=True,
        )
        reply = result["text"]
        intencion = "reserva_caliente" if any(k in body.message.lower() for k in ("reserv", "enero", "febrero", "book", "disponib", "cupo")) else "consulta"
        save_turn(body.tenant_id, body.user_id, body.message, reply, intencion, False, body.canal)
        return {
            "reply": reply,
            "intencion": intencion,
            "bot_pausado": False,
            "model": result.get("model"),
            "usage": result.get("usage"),
            "latency_ms": result.get("latency_ms"),
            "tenant_id": body.tenant_id,
        }

    @router.get("/leads", dependencies=[Depends(verify_api_key)])
    def list_leads(limit: int = Query(default=30, ge=1, le=200)) -> dict[str, Any]:
        init_db()
        with sqlite3.connect(_db_path()) as conn:
            rows = conn.execute(
                "SELECT id, tenant_id, user_id, canal, ultimo_mensaje, respuesta, intencion, bot_pausado, created_at FROM leads ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        leads = [
            {
                "id": r[0], "tenant_id": r[1], "user_id": r[2], "canal": r[3],
                "ultimo_mensaje": r[4], "respuesta": r[5], "intencion": r[6],
                "bot_pausado": bool(r[7]), "created_at": r[8],
            }
            for r in rows
        ]
        return {"leads": leads, "count": len(leads)}

    @router.get("/conversations/{tenant_id}/{user_id}", dependencies=[Depends(verify_api_key)])
    def read_conversation(tenant_id: str, user_id: str) -> dict[str, Any]:
        return {
            "tenant_id": tenant_id,
            "user_id": user_id,
            "bot_pausado": is_bot_paused(tenant_id, user_id),
            "messages": get_history(tenant_id, user_id, limit=20),
        }

    @router.post("/conversations/{tenant_id}/{user_id}/pause", dependencies=[Depends(verify_api_key)])
    def pause_conversation(tenant_id: str, user_id: str, body: PauseRequest) -> dict[str, Any]:
        set_bot_paused(tenant_id, user_id, body.paused)
        return {"tenant_id": tenant_id, "user_id": user_id, "bot_pausado": body.paused}

    @router.get("/webhooks/whatsapp", response_class=PlainTextResponse)
    async def whatsapp_verify(
        hub_mode: str = Query(default="", alias="hub.mode"),
        hub_verify_token: str = Query(default="", alias="hub.verify_token"),
        hub_challenge: str = Query(default="", alias="hub.challenge"),
    ) -> str:
        expected = os.getenv("WHATSAPP_VERIFY_TOKEN", "")
        if hub_mode == "subscribe" and expected and hmac.compare_digest(hub_verify_token, expected):
            return hub_challenge
        raise HTTPException(status_code=403, detail="Token de verificación inválido")

    def _process_wa_message(tenant_id: str, sender: str, text: str) -> None:
        if is_bot_paused(tenant_id, sender):
            return
        if should_escalate_to_human(text):
            reply = "Entendido, derivo tu mensaje al encargado para atenderte personalmente. 🙌"
            save_turn(tenant_id, sender, text, reply, "solicita_humano", True, "whatsapp")
            _send_whatsapp_text(sender, reply)
            return
        tenant = get_active_tenant(tenant_id)
        history = get_history(tenant_id, sender, limit=12)
        result = ask_claude(
            prompt=_format_prompt_with_history(history, text),
            system=tenant.system_prompt,
            tier=tenant.default_tier,
            tenant_id=tenant_id,
            max_tokens=tenant.max_tokens,
            use_cache=True,
        )
        save_turn(tenant_id, sender, text, result["text"], "consulta", False, "whatsapp")
        _send_whatsapp_text(sender, result["text"])

    @router.post("/webhooks/whatsapp")
    async def whatsapp_ingest(request: Request, background_tasks: BackgroundTasks) -> dict[str, str]:
        raw = await request.body()
        if not _verify_meta_signature(raw, request.headers.get("X-Hub-Signature-256")):
            raise HTTPException(status_code=401, detail="Firma Meta inválida")
        payload = json.loads(raw.decode("utf-8") or "{}")
        tenant_id = os.getenv("WHATSAPP_DEFAULT_TENANT", "aysen_alojamiento_demo")
        for entry in payload.get("entry", []):
            for change in entry.get("changes", []):
                for msg in change.get("value", {}).get("messages", []):
                    wamid = msg.get("id", "")
                    sender = msg.get("from", "")
                    text = msg.get("text", {}).get("body", "")
                    if wamid and sender and text and _mark_wamid_seen(wamid):
                        background_tasks.add_task(_process_wa_message, tenant_id, sender, text)
        return {"status": "ok"}

    return router
