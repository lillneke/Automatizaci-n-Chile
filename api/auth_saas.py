from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import re
import secrets
from api.db import get_conn, is_postgres
from api.waiver_222 import sign_booking_token, init_waiver_db
import time
from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.responses import HTMLResponse, PlainTextResponse
from pydantic import BaseModel, Field

from anthropic_client import ask_claude
from api.saas_ui import LANDING_HTML, APP_HTML, build_public_storefront_html
from api.turismo_aysen import (
    _db_path,
    _format_prompt_with_history,
    get_history,
    init_db,
    is_bot_paused,
    save_turn,
    set_bot_paused,
    should_escalate_to_human,
)


def _secret_bytes() -> bytes:
    return (os.getenv("JARVIS_SECRET") or "kriolum-dev-secret-change-me").encode("utf-8")


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def hash_password(password: str, salt: str | None = None) -> str:
    salt_hex = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), 200_000)
    return f"{salt_hex}${dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt_hex, dk_hex = stored.split("$", 1)
    except ValueError:
        return False
    check = hash_password(password, salt_hex).split("$", 1)[1]
    return hmac.compare_digest(check, dk_hex)


def create_session_token(user_id: int, tenant_id: str, email: str) -> str:
    payload = {
        "uid": user_id,
        "tid": tenant_id,
        "email": email,
        "exp": int(time.time()) + 86400,
    }
    raw = base64.urlsafe_b64encode(json.dumps(payload, separators=(",", ":")).encode()).decode()
    sig = hmac.new(_secret_bytes(), raw.encode(), hashlib.sha256).hexdigest()
    return f"{raw}.{sig}"


def decode_session_token(token: str) -> dict[str, Any]:
    try:
        raw, sig = token.split(".", 1)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail="Sesión inválida") from exc
    expected = hmac.new(_secret_bytes(), raw.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, expected):
        raise HTTPException(status_code=401, detail="Sesión inválida")
    data = json.loads(base64.urlsafe_b64decode(raw.encode()).decode())
    if int(data.get("exp", 0)) < int(time.time()):
        raise HTTPException(status_code=401, detail="Sesión expirada")
    return data


def _slugify(name: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
    return (s or "operador")[:40]


def init_saas_db() -> None:
    init_db()
    with get_conn() as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS saas_tenants (
                tenant_id TEXT PRIMARY KEY,
                business_name TEXT NOT NULL,
                vertical TEXT NOT NULL,
                city TEXT NOT NULL,
                whatsapp TEXT NOT NULL DEFAULT '',
                tarifas TEXT NOT NULL DEFAULT '',
                politicas TEXT NOT NULL DEFAULT '',
                trial_ends_at TEXT NOT NULL,
                created_at TEXT NOT NULL
            )"""
        )
        conn.execute(
            """CREATE TABLE IF NOT EXISTS saas_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tenant_id TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'owner',
                created_at TEXT NOT NULL
            )"""
        )
        conn.execute(
            """CREATE TABLE IF NOT EXISTS saas_bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tenant_id TEXT NOT NULL,
                guest_name TEXT NOT NULL,
                guest_contact TEXT NOT NULL DEFAULT '',
                service_name TEXT NOT NULL,
                travel_date TEXT NOT NULL,
                pax INTEGER NOT NULL DEFAULT 2,
                amount_clp INTEGER NOT NULL DEFAULT 0,
                currency TEXT NOT NULL DEFAULT 'CLP',
                status TEXT NOT NULL DEFAULT 'por_confirmar',
                ficha_222_ok INTEGER NOT NULL DEFAULT 0,
                boleta_sii_ok INTEGER NOT NULL DEFAULT 0,
                notes TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            )"""
        )
        # Semilla real de Turismo Onix Patagonia si no existe
        exists = conn.execute("SELECT 1 FROM saas_tenants WHERE tenant_id='turismo_onix_patagonia'").fetchone()
        if not exists:
            now = _now_iso()
            trial = (datetime.now(timezone.utc) + timedelta(days=30)).isoformat()
            conn.execute(
                """INSERT INTO saas_tenants (tenant_id, business_name, vertical, city, whatsapp, tarifas, politicas, trial_ends_at, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    "turismo_onix_patagonia",
                    "Turismo Onix Patagonia",
                    "Excursiones y Navegación",
                    "Cochrane, Región de Aysén",
                    "+56 9 6216 1256",
                    "Frente del Glaciar (5h, fácil, mín 2 pax): $110.000 CLP con transporte / $90.000 sin transporte.\n"
                    "Laguna Andina (7h, media-fácil, mín 3 pax, incluye snack y contacto con hielo): $160.000 CLP con transporte / $140.000 sin transporte.\n"
                    "Valores 2026 IVA incluido. Navegación por lago Calluqueo siempre incluida.",
                    "Sin anticipo: pago el día de la excursión antes de salir. Cancelación >7 días o clima/seguridad = devolución 100%. "
                    "Ficha de Aceptación de Riesgo obligatoria (Decreto N°222) antes de salir. Registrados en SERNATUR, pioneros desde 2010.",
                    trial,
                    now,
                ),
            )


def get_current_user(authorization: str | None = Header(default=None)) -> dict[str, Any]:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Debes iniciar sesión")
    return decode_session_token(authorization.split(" ", 1)[1].strip())


def build_tenant_system_prompt(t: dict[str, Any]) -> str:
    return (
        f"Eres el asesor comercial oficial de {t['business_name']} ({t['vertical']}) ubicado en {t['city']}. "
        "Responde en el mismo idioma del pasajero (español, inglés o portugués) con tono cálido, sobrio y profesional.\n"
        f"<conocimiento_oficial>\nTarifas:\n{t['tarifas']}\n\nPolíticas y seguridad:\n{t['politicas']}\n"
        f"Contacto oficial: {t['whatsapp']}\n</conocimiento_oficial>\n"
        "REGLAS DURAS:\n"
        "1. NUNCA inventes tarifas, descuentos ni cupos confirmados fuera de <conocimiento_oficial>.\n"
        "2. Cierra siempre pidiendo fecha estimada y cantidad de pasajeros para avanzar la reserva.\n"
        "3. Ante reclamos, solicitudes de rebaja o pedido de hablar con una persona, deriva de inmediato al dueño."
    )


def get_saas_tenant(tenant_id: str) -> dict[str, Any]:
    init_saas_db()
    with get_conn() as conn:
        row = conn.execute(
            "SELECT tenant_id, business_name, vertical, city, whatsapp, tarifas, politicas, trial_ends_at FROM saas_tenants WHERE tenant_id=?",
            (tenant_id,),
        ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")
    return {
        "tenant_id": row[0], "business_name": row[1], "vertical": row[2], "city": row[3],
        "whatsapp": row[4], "tarifas": row[5], "politicas": row[6], "trial_ends_at": row[7],
    }


class RegisterBody(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    business_name: str = Field(..., min_length=2, max_length=120)
    vertical: str = Field(default="Alojamiento / Cabañas")
    city: str = Field(default="Coyhaique, Aysén")
    email: str = Field(..., min_length=5, max_length=160)
    password: str = Field(..., min_length=6, max_length=120)


class LoginBody(BaseModel):
    email: str = Field(..., min_length=5, max_length=160)
    password: str = Field(..., min_length=1, max_length=120)


class BookingCreate(BaseModel):
    guest_name: str = Field(..., min_length=2, max_length=120)
    guest_contact: str = Field(default="", max_length=80)
    service_name: str = Field(..., min_length=2, max_length=140)
    travel_date: str = Field(..., min_length=4, max_length=30)
    pax: int = Field(default=2, ge=1, le=50)
    amount_clp: int = Field(default=0, ge=0)
    currency: str = Field(default="CLP")
    notes: str = Field(default="", max_length=500)


class BookingPatch(BaseModel):
    status: str | None = None
    ficha_222_ok: bool | None = None
    boleta_sii_ok: bool | None = None


class ConfigUpdate(BaseModel):
    business_name: str = Field(..., min_length=2, max_length=120)
    vertical: str = Field(..., min_length=2, max_length=80)
    city: str = Field(..., min_length=2, max_length=120)
    whatsapp: str = Field(default="", max_length=60)
    tarifas: str = Field(default="", max_length=3000)
    politicas: str = Field(default="", max_length=3000)


class PublicChatBody(BaseModel):
    user_id: str = Field(default="visitante_web", min_length=1, max_length=80)
    message: str = Field(..., min_length=1, max_length=1500)


def create_saas_router() -> APIRouter:
    router = APIRouter()
    init_saas_db()

    @router.get("/health/db")
    def health_db() -> dict[str, str]:
        init_saas_db()
        init_waiver_db()
        with get_conn() as conn:
            conn.execute("SELECT 1").fetchone()
        return {"status": "ok", "engine": "postgres" if is_postgres() else "sqlite"}

    @router.get("/", response_class=HTMLResponse)
    @router.get("/login", response_class=HTMLResponse)
    async def landing_login() -> str:
        return LANDING_HTML

    @router.get("/app", response_class=HTMLResponse)
    async def private_app() -> str:
        return APP_HTML

    @router.get("/t/{tenant_id}", response_class=HTMLResponse)
    async def public_storefront(tenant_id: str) -> str:
        t = get_saas_tenant(tenant_id)
        return build_public_storefront_html(t)

    @router.post("/auth/register")
    def register(body: RegisterBody) -> dict[str, Any]:
        init_saas_db()
        email = body.email.strip().lower()
        base_slug = _slugify(body.business_name)
        now = _now_iso()
        trial = (datetime.now(timezone.utc) + timedelta(days=14)).isoformat()
        with get_conn() as conn:
            if conn.execute("SELECT 1 FROM saas_users WHERE email=?", (email,)).fetchone():
                raise HTTPException(status_code=409, detail="Ese correo ya está registrado")
            tid = base_slug
            if conn.execute("SELECT 1 FROM saas_tenants WHERE tenant_id=?", (tid,)).fetchone():
                tid = f"{base_slug}_{secrets.token_hex(2)}"
            conn.execute(
                """INSERT INTO saas_tenants (tenant_id, business_name, vertical, city, tarifas, politicas, trial_ends_at, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    tid, body.business_name.strip(), body.vertical.strip(), body.city.strip(),
                    "Agrega tus tarifas oficiales aquí desde la pestaña Mi Empresa.",
                    "Agrega tus políticas de cancelación, clima y ficha Decreto N°222 aquí.",
                    trial, now,
                ),
            )
            cur = conn.execute(
                "INSERT INTO saas_users (tenant_id, email, full_name, password_hash, role, created_at) VALUES (?, ?, ?, ?, 'owner', ?) RETURNING id",
                (tid, email, body.full_name.strip(), hash_password(body.password), now),
            )
            uid = int(cur.fetchone()[0])
        token = create_session_token(uid, tid, email)
        return {"token": token, "tenant_id": tid, "email": email, "trial_ends_at": trial}

    @router.post("/auth/login")
    def login(body: LoginBody) -> dict[str, Any]:
        init_saas_db()
        email = body.email.strip().lower()
        with get_conn() as conn:
            row = conn.execute(
                "SELECT id, tenant_id, email, full_name, password_hash FROM saas_users WHERE email=?",
                (email,),
            ).fetchone()
        if not row or not verify_password(body.password, row[4]):
            raise HTTPException(status_code=401, detail="Correo o contraseña incorrectos")
        token = create_session_token(row[0], row[1], row[2])
        return {"token": token, "tenant_id": row[1], "email": row[2], "full_name": row[3]}

    @router.get("/app/workspace")
    def get_workspace(user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
        tid = user["tid"]
        tenant = get_saas_tenant(tid)
        with get_conn() as conn:
            b_rows = conn.execute(
                """SELECT id, guest_name, guest_contact, service_name, travel_date, pax, amount_clp, currency,
                          status, ficha_222_ok, boleta_sii_ok, notes, created_at
                   FROM saas_bookings WHERE tenant_id=? ORDER BY id DESC LIMIT 100""",
                (tid,),
            ).fetchall()
            l_rows = conn.execute(
                """SELECT id, user_id, canal, ultimo_mensaje, respuesta, intencion, bot_pausado, created_at
                   FROM leads WHERE tenant_id=? ORDER BY id DESC LIMIT 50""",
                (tid,),
            ).fetchall()
        bookings = [
            {
                "id": r[0], "guest_name": r[1], "guest_contact": r[2], "service_name": r[3],
                "travel_date": r[4], "pax": r[5], "amount_clp": r[6], "currency": r[7],
                "status": r[8], "ficha_222_ok": bool(r[9]), "boleta_sii_ok": bool(r[10]),
                "notes": r[11], "created_at": r[12], "waiver_url": f"/ficha/{r[0]}/{sign_booking_token(r[0], tid)}",
            }
            for r in b_rows
        ]
        leads = [
            {
                "id": r[0], "user_id": r[1], "canal": r[2], "ultimo_mensaje": r[3],
                "respuesta": r[4], "intencion": r[5], "bot_pausado": bool(r[6]), "created_at": r[7],
            }
            for r in l_rows
        ]
        total_clp = sum(b["amount_clp"] for b in bookings if b["currency"] == "CLP")
        total_fx = sum(b["amount_clp"] for b in bookings if b["currency"] != "CLP")
        pending_sii = sum(1 for b in bookings if not b["boleta_sii_ok"])
        pending_222 = sum(1 for b in bookings if not b["ficha_222_ok"])
        return {
            "user": {"email": user["email"], "tenant_id": tid},
            "tenant": tenant,
            "bookings": bookings,
            "leads": leads,
            "finance": {
                "total_clp": total_clp,
                "iva_estimado_clp": round(total_clp - (total_clp / 1.19)) if total_clp else 0,
                "total_extranjero_clp": total_fx,
                "pending_boleta_sii": pending_sii,
                "pending_ficha_222": pending_222,
            },
        }

    @router.post("/app/bookings")
    def create_booking(body: BookingCreate, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
        init_saas_db()
        tid = user["tid"]
        with get_conn() as conn:
            cur = conn.execute(
                """INSERT INTO saas_bookings (tenant_id, guest_name, guest_contact, service_name, travel_date, pax, amount_clp, currency, notes, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?) RETURNING id""",
                (tid, body.guest_name.strip(), body.guest_contact.strip(), body.service_name.strip(),
                 body.travel_date.strip(), body.pax, body.amount_clp, body.currency.upper(), body.notes.strip(), _now_iso()),
            )
            bid = int(cur.fetchone()[0])
        return {"id": bid, "status": "created"}

    @router.patch("/app/bookings/{booking_id}")
    def update_booking(booking_id: int, body: BookingPatch, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
        tid = user["tid"]
        fields: list[str] = []
        vals: list[Any] = []
        if body.status is not None:
            fields.append("status=?"); vals.append(body.status)
        if body.ficha_222_ok is not None:
            fields.append("ficha_222_ok=?"); vals.append(1 if body.ficha_222_ok else 0)
        if body.boleta_sii_ok is not None:
            fields.append("boleta_sii_ok=?"); vals.append(1 if body.boleta_sii_ok else 0)
        if not fields:
            return {"status": "noop"}
        vals.extend([booking_id, tid])
        with get_conn() as conn:
            cur = conn.execute(f"UPDATE saas_bookings SET {', '.join(fields)} WHERE id=? AND tenant_id=?", vals)
            if cur.rowcount == 0:
                raise HTTPException(status_code=404, detail="Reserva no encontrada")
        return {"status": "updated"}

    @router.post("/app/config")
    def update_config(body: ConfigUpdate, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
        tid = user["tid"]
        with get_conn() as conn:
            conn.execute(
                """UPDATE saas_tenants SET business_name=?, vertical=?, city=?, whatsapp=?, tarifas=?, politicas=?
                   WHERE tenant_id=?""",
                (body.business_name.strip(), body.vertical.strip(), body.city.strip(),
                 body.whatsapp.strip(), body.tarifas.strip(), body.politicas.strip(), tid),
            )
        return {"status": "updated", "tenant_id": tid}

    @router.post("/app/chat")
    def private_test_chat(body: PublicChatBody, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
        tid = user["tid"]
        t = get_saas_tenant(tid)
        if is_bot_paused(tid, body.user_id):
            return {"reply": "Conversación en modo humano (bot pausado).", "bot_pausado": True}
        if should_escalate_to_human(body.message):
            reply = f"Derivo tu solicitud de inmediato al equipo de {t['business_name']} para atenderte personalmente."
            save_turn(tid, body.user_id, body.message, reply, "solicita_humano", True, "panel_privado")
            return {"reply": reply, "bot_pausado": True, "intencion": "solicita_humano"}
        history = get_history(tid, body.user_id, limit=12)
        res = ask_claude(
            prompt=_format_prompt_with_history(history, body.message),
            system=build_tenant_system_prompt(t),
            tier="fast",
            tenant_id=tid,
            max_tokens=450,
            use_cache=True,
        )
        intencion = "reserva_caliente" if any(k in body.message.lower() for k in ("reserv", "enero", "febrero", "cupo", "disponib", "book")) else "consulta"
        save_turn(tid, body.user_id, body.message, res["text"], intencion, False, "panel_privado")
        return {"reply": res["text"], "bot_pausado": False, "intencion": intencion, "latency_ms": res.get("latency_ms")}

    @router.post("/app/conversations/{user_id}/pause")
    def private_pause(user_id: str, paused: bool = True, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
        set_bot_paused(user["tid"], user_id, paused)
        return {"bot_pausado": paused}

    @router.get("/app/finance/export", response_class=PlainTextResponse)
    def export_finance_csv(user: dict[str, Any] = Depends(get_current_user)) -> str:
        tid = user["tid"]
        with get_conn() as conn:
            rows = conn.execute(
                """SELECT travel_date, guest_name, service_name, pax, amount_clp, currency, status, ficha_222_ok, boleta_sii_ok
                   FROM saas_bookings WHERE tenant_id=? ORDER BY travel_date DESC""",
                (tid,),
            ).fetchall()
        lines = ["fecha_servicio,pasajero,servicio,pax,monto_clp,moneda,doc_sii_sugerido,estado,ficha_222,boleta_sii"]
        for r in rows:
            doc_sii = "Factura Exportacion (Exento IVA)" if r[5] != "CLP" else "Boleta Electronica (IVA 19%)"
            lines.append(f'"{r[0]}","{r[1]}","{r[2]}",{r[3]},{r[4]},"{r[5]}","{doc_sii}","{r[6]}",{"SI" if r[7] else "NO"},{"EMITIDA" if r[8] else "PENDIENTE"}')
        return "\n".join(lines)


    @router.get("/admin/backup")
    def admin_backup(x_api_key: str | None = Header(default=None, alias="X-API-KEY")) -> dict[str, Any]:
        expected = os.getenv("JARVIS_SECRET", "")
        if not expected or not x_api_key or not hmac.compare_digest(x_api_key, expected):
            raise HTTPException(status_code=401, detail="API key inválida o ausente")
        init_saas_db()
        init_waiver_db()
        tables = ("saas_tenants", "saas_users", "saas_bookings", "saas_waivers", "leads", "conversations", "messages")
        dump: dict[str, Any] = {"exported_at": _now_iso(), "engine": "postgres" if is_postgres() else "sqlite", "tables": {}}
        with get_conn() as conn:
            for tbl in tables:
                rows = conn.execute(f"SELECT * FROM {tbl}").fetchall()
                dump["tables"][tbl] = [list(r) for r in rows]
        return dump

    return router
