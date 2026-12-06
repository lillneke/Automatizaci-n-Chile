from __future__ import annotations

import hashlib
import hmac
import html as _html
import os
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from api.db import get_conn


def _secret() -> bytes:
    return (os.getenv("JARVIS_SECRET") or "kriolum-dev-secret").encode("utf-8")


def sign_booking_token(booking_id: int, tenant_id: str) -> str:
    msg = f"{booking_id}:{tenant_id}".encode("utf-8")
    return hmac.new(_secret(), msg, hashlib.sha256).hexdigest()[:20]


def init_waiver_db() -> None:
    with get_conn() as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS saas_waivers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                booking_id INTEGER NOT NULL,
                tenant_id TEXT NOT NULL,
                language TEXT NOT NULL DEFAULT 'es',
                full_name TEXT NOT NULL,
                doc_id TEXT NOT NULL,
                emergency_contact TEXT NOT NULL,
                medical_notes TEXT NOT NULL DEFAULT '',
                accepted INTEGER NOT NULL DEFAULT 1,
                ip_addr TEXT NOT NULL DEFAULT '',
                signed_at TEXT NOT NULL
            )"""
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_waivers_booking ON saas_waivers (booking_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_bookings_tenant_date ON saas_bookings (tenant_id, travel_date)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_leads_tenant ON leads (tenant_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_messages_tenant_user ON messages (tenant_id, user_id)")


class WaiverSubmit(BaseModel):
    language: str = Field(default="es")
    full_name: str = Field(..., min_length=2, max_length=120)
    doc_id: str = Field(..., min_length=4, max_length=60)
    emergency_contact: str = Field(..., min_length=5, max_length=120)
    medical_notes: str = Field(default="", max_length=500)
    accepted: bool = Field(...)


def _render_waiver_html(b: dict[str, Any], sig: str, already_signed: bool) -> str:
    biz = _html.escape(b["business_name"])
    serv = _html.escape(b["service_name"])
    dt = _html.escape(b["travel_date"])
    guest = _html.escape(b["guest_name"])
    done_cls = "" if already_signed else "hidden"
    form_cls = "hidden" if already_signed else ""
    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Ficha Decreto N°222 · {biz}</title>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  body{{margin:0;background:#FAF8F4;color:#1C1A17;font-family:'Inter',sans-serif;line-height:1.5}}
  .wrap{{max-width:600px;margin:0 auto;padding:24px 16px 48px}}
  .card{{background:#fff;border:1px solid rgba(28,26,23,.12);border-radius:16px;padding:22px}}
  h1{{font-family:'Instrument Serif',serif;font-size:34px;font-weight:400;margin:6px 0 8px;line-height:1.1}}
  .field{{margin-bottom:13px}} label{{display:block;font-size:12px;font-weight:600;margin-bottom:4px}}
  input,textarea{{width:100%;box-sizing:border-box;background:#FAF8F4;border:1px solid rgba(28,26,23,.2);border-radius:10px;padding:10px 12px;font-size:14px}}
  .btn{{width:100%;background:#1B4332;color:#FAF8F4;border:none;padding:12px;border-radius:10px;font-size:14px;font-weight:600;cursor:pointer}}
  .lang{{display:flex;gap:6px;justify-content:flex-end;margin-bottom:12px}}
  .lbtn{{background:#fff;border:1px solid rgba(28,26,23,.18);padding:5px 10px;border-radius:8px;font-size:12px;font-weight:600;cursor:pointer}}
  .lbtn.act{{background:#1B4332;color:#fff;border-color:#1B4332}}
  .ok{{background:#EBF3EE;border:1px solid rgba(27,67,50,.25);color:#1B4332;padding:16px;border-radius:12px;font-size:14px}}
  .hidden{{display:none}}
</style></head>
<body><div class="wrap">
  <div class="lang">
    <button id="bEs" class="lbtn act" type="button">Español</button>
    <button id="bEn" class="lbtn" type="button">English</button>
  </div>
  <div class="card">
    <div style="font-size:11.5px;font-weight:600;text-transform:uppercase;letter-spacing:.08em;color:#1B4332">{biz} · SERNATUR Decreto N°222</div>
    <h1 id="tTitle">Ficha de Inscripción y Aceptación de Riesgo</h1>
    <p id="tSub" style="font-size:13.5px;color:#635E56;margin:0 0 18px">Actividad: <b>{serv}</b> · Fecha: <b>{dt}</b></p>
    <div id="doneBox" class="ok {done_cls}"><b>Ficha firmada y registrada correctamente.</b> El operador ya recibió tu confirmación para la salida.</div>
    <form id="wForm" class="{form_cls}">
      <div class="field"><label id="lName">Nombre completo</label><input id="fName" required value="{guest}"></div>
      <div class="field"><label id="lDoc">RUT o Número de Pasaporte</label><input id="fDoc" required placeholder="Ej: 18.123.456-7 / Passport"></div>
      <div class="field"><label id="lEmg">Contacto de emergencia (Nombre y teléfono)</label><input id="fEmg" required placeholder="Ej: María Pérez +56 9 ..."></div>
      <div class="field"><label id="lMed">Alergias o condiciones médicas relevantes (opcional)</label><textarea id="fMed" rows="2" placeholder="Ninguna / None"></textarea></div>
      <div class="field" style="display:flex;gap:10px;align-items:flex-start">
        <input id="fAcc" type="checkbox" required style="width:auto;margin-top:4px">
        <span id="lAcc" style="font-size:12.5px;color:#635E56">Declaro haber recibido información sobre los riesgos propios de la actividad de turismo aventura (Decreto N°222), contar con condición física adecuada y aceptar las instrucciones de seguridad del guía.</span>
      </div>
      <button id="bSub" class="btn" type="submit">Firmar y enviar ficha</button>
    </form>
  </div>
</div>
<script>
let lang='es';
const $ = id => document.getElementById(id);
const T = {{
  es: {{t:'Ficha de Inscripción y Aceptación de Riesgo',n:'Nombre completo',d:'RUT o Número de Pasaporte',e:'Contacto de emergencia (Nombre y teléfono)',m:'Alergias o condiciones médicas relevantes (opcional)',a:'Declaro haber recibido información sobre los riesgos propios de la actividad de turismo aventura (Decreto N°222), contar con condición física adecuada y aceptar las instrucciones de seguridad del guía.',b:'Firmar y enviar ficha'}},
  en: {{t:'Registration & Risk Acceptance Form',n:'Full Name',d:'Passport or National ID Number',e:'Emergency Contact (Name & Phone)',m:'Relevant medical conditions or allergies (optional)',a:'I declare that I have been informed of the inherent risks of this adventure tourism activity (Chilean Decree N°222), have adequate physical condition, and agree to follow all safety instructions from the guide.',b:'Sign and submit form'}}
}};
function setL(l){{
  lang=l; $('bEs').classList.toggle('act',l==='es'); $('bEn').classList.toggle('act',l==='en');
  $('tTitle').textContent=T[l].t; $('lName').textContent=T[l].n; $('lDoc').textContent=T[l].d;
  $('lEmg').textContent=T[l].e; $('lMed').textContent=T[l].m; $('lAcc').textContent=T[l].a; $('bSub').textContent=T[l].b;
}}
$('bEs').onclick=()=>setL('es'); $('bEn').onclick=()=>setL('en');
$('wForm').onsubmit = async e => {{
  e.preventDefault();
  const r = await fetch('/ficha/{b["id"]}/{sig}', {{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{language:lang,full_name:$('fName').value,doc_id:$('fDoc').value,emergency_contact:$('fEmg').value,medical_notes:$('fMed').value,accepted:$('fAcc').checked}})}});
  if(r.ok){{ $('wForm').classList.add('hidden'); $('doneBox').classList.remove('hidden'); }}
}};
</script></body></html>"""


def create_waiver_router() -> APIRouter:
    router = APIRouter()

    def _load_booking(booking_id: int, sig: str) -> dict[str, Any]:
        init_waiver_db()
        with get_conn() as conn:
            row = conn.execute(
                """SELECT b.id, b.tenant_id, b.guest_name, b.service_name, b.travel_date, b.ficha_222_ok, t.business_name
                   FROM saas_bookings b JOIN saas_tenants t ON b.tenant_id = t.tenant_id
                   WHERE b.id=?""",
                (booking_id,),
            ).fetchone()
        if not row or not hmac.compare_digest(sign_booking_token(row[0], row[1]), sig):
            raise HTTPException(status_code=404, detail="Enlace de ficha inválido")
        return {
            "id": row[0], "tenant_id": row[1], "guest_name": row[2], "service_name": row[3],
            "travel_date": row[4], "ficha_222_ok": bool(row[5]), "business_name": row[6],
        }

    @router.get("/ficha/{booking_id}/{sig}", response_class=HTMLResponse)
    def view_waiver(booking_id: int, sig: str) -> str:
        b = _load_booking(booking_id, sig)
        return _render_waiver_html(b, sig, b["ficha_222_ok"])

    @router.post("/ficha/{booking_id}/{sig}")
    def submit_waiver(booking_id: int, sig: str, body: WaiverSubmit, request: Request) -> dict[str, str]:
        if not body.accepted:
            raise HTTPException(status_code=400, detail="Debes aceptar las condiciones")
        b = _load_booking(booking_id, sig)
        ip = request.client.host if request.client else ""
        now = datetime.now(timezone.utc).isoformat()
        with get_conn() as conn:
            conn.execute(
                """INSERT INTO saas_waivers (booking_id, tenant_id, language, full_name, doc_id, emergency_contact, medical_notes, accepted, ip_addr, signed_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?, ?)""",
                (booking_id, b["tenant_id"], body.language, body.full_name.strip(), body.doc_id.strip(),
                 body.emergency_contact.strip(), body.medical_notes.strip(), ip, now),
            )
            conn.execute("UPDATE saas_bookings SET ficha_222_ok=1 WHERE id=? AND tenant_id=?", (booking_id, b["tenant_id"]))
        return {"status": "signed"}

    return router
