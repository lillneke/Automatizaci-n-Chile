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


DEMO_HTML = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Asistente Turístico Patagonia Aysén · Demo</title>
<style>
  *{box-sizing:border-box}
  body{margin:0;font-family:-apple-system,BlinkMacSystemFont,Inter,sans-serif;background:#090d16;color:#f8fafc}
  .wrap{max-width:980px;margin:0 auto;padding:16px}
  .top{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;margin-bottom:14px}
  .brand h1{margin:0;font-size:20px;letter-spacing:-.02em}
  .brand p{margin:3px 0 0;font-size:12px;color:#94a3b8}
  .pill{display:inline-flex;align-items:center;gap:6px;padding:6px 12px;border-radius:99px;font-size:12px;font-weight:700;border:1px solid #1e293b;background:#111827;color:#34d399;cursor:pointer}
  .tabs{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px}
  .tab{padding:9px 14px;border-radius:12px;border:1px solid #1f2937;background:#111827;color:#cbd5e1;font-size:13px;font-weight:700;cursor:pointer}
  .tab.active{background:#7c3aed;border-color:#7c3aed;color:#fff}
  .grid{display:grid;grid-template-columns:1fr;gap:14px}
  @media(min-width:800px){.grid{grid-template-columns:1.3fr .95fr}}
  .card{background:#111827;border:1px solid #1f2937;border-radius:18px;padding:14px}
  .hero-btn{width:100%;padding:12px 14px;border-radius:12px;border:none;background:linear-gradient(90deg,#10b981,#059669);color:#022c22;font-weight:800;font-size:14px;cursor:pointer;margin-bottom:10px}
  .hero-btn:disabled{opacity:.6;cursor:wait}
  .chips{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px}
  .chip{padding:6px 10px;border-radius:99px;border:1px solid #334155;background:#0f172a;color:#e2e8f0;font-size:12px;cursor:pointer}
  .chip:hover{border-color:#7c3aed}
  .chat{height:350px;overflow-y:auto;background:#0b141a;border-radius:14px;padding:12px;display:flex;flex-direction:column;gap:9px;margin-bottom:10px;border:1px solid #1f2937}
  .msg{max-width:86%;padding:10px 13px;border-radius:14px;font-size:14px;line-height:1.45;white-space:pre-wrap}
  .u{align-self:flex-end;background:#005c4b;color:#fff;border-bottom-right-radius:4px}
  .b{align-self:flex-start;background:#1f2c34;color:#f1f5f9;border-bottom-left-radius:4px}
  .meta{font-size:10px;color:#94a3b8;margin-top:4px}
  .row{display:flex;gap:8px;align-items:center}
  input,textarea{background:#0f172a;color:#f8fafc;border:1px solid #334155;border-radius:11px;padding:10px 12px;font-size:14px;width:100%}
  .btn{padding:10px 14px;border-radius:11px;border:none;background:#7c3aed;color:#fff;font-weight:700;font-size:13px;cursor:pointer;white-space:nowrap}
  .btn.sec{background:#1e293b;color:#e2e8f0;border:1px solid #334155}
  .btn.danger{background:#dc2626}
  .lead{background:#0f172a;border:1px solid #1f2937;border-radius:12px;padding:10px;margin-bottom:8px;font-size:12px}
  .tag{display:inline-block;padding:2px 8px;border-radius:99px;font-weight:700;font-size:11px;margin-right:6px;background:#312e81;color:#c7d2fe}
  .tag.hot{background:#065f46;color:#a7f3d0}
  .tag.hum{background:#7f1d1d;color:#fecaca}
  .modal{position:fixed;inset:0;background:rgba(2,6,23,.82);display:none;align-items:center;justify-content:center;padding:16px;z-index:50}
  .modal.open{display:flex}
  .box{background:#111827;border:1px solid #334155;border-radius:18px;padding:18px;max-width:420px;width:100%}
  .hidden{display:none}
</style>
</head>
<body>
<div class="wrap">
  <div class="top">
    <div class="brand">
      <h1>Asistente Turístico · Patagonia Aysén</h1>
      <p>Atención 24/7 en Español, Inglés y Portugués · Derivación automática al dueño</p>
    </div>
    <button id="keyPill" class="pill" type="button">🔑 Activar modo en vivo</button>
  </div>

  <div class="tabs">
    <button class="tab active" data-tenant="aysen_alojamiento_demo" type="button">🏡 Cabañas &amp; Lodge</button>
    <button class="tab" data-tenant="aysen_tours_demo" type="button">🚤 Tours &amp; Navegación</button>
    <button id="setupTab" class="tab" type="button">⚙️ Cargar mi negocio</button>
  </div>

  <div id="demoView" class="grid">
    <div class="card">
      <button id="autoBtn" class="hero-btn" type="button">▶ Ver Demo Automática (5 preguntas reales)</button>
      <div id="chips" class="chips"></div>
      <div id="chat" class="chat">
        <div class="msg b">¡Hola! Soy el asistente de prueba para operadores turísticos de Aysén. Toca el botón verde arriba para ver una demostración automática de 5 preguntas reales, o elige una pregunta rápida.</div>
      </div>
      <div class="row">
        <input id="msg" placeholder="Escribe como si fueras un turista...">
        <button id="sendBtn" class="btn" type="button">Enviar</button>
      </div>
    </div>

    <div class="card">
      <div class="row" style="justify-content:space-between;margin-bottom:10px">
        <h3 style="margin:0;font-size:15px">Interesados capturados</h3>
        <button id="pauseBtn" class="btn sec" type="button">⏸ Pausar Bot</button>
      </div>
      <div style="font-size:12px;color:#94a3b8;margin-bottom:10px">Cada consulta queda guardada automáticamente. Si hay reclamo o pedido especial, el bot se pausa solo para que responda el dueño.</div>
      <div id="leads" style="max-height:360px;overflow-y:auto;color:#94a3b8;font-size:13px">Inicia una conversación para ver los interesados aquí.</div>
    </div>
  </div>

  <div id="setupView" class="card hidden">
    <h3 style="margin:0 0 6px;font-size:17px">Configuración rápida para nuevos clientes (sin código)</h3>
    <p style="margin:0 0 14px;font-size:13px;color:#94a3b8">Llena estos 4 datos con el dueño del negocio y genera su ficha lista para activar en WhatsApp.</p>
    <div style="display:grid;gap:10px">
      <input id="sName" placeholder="Nombre del negocio (ej: Cabañas Río Baker)">
      <input id="sPrices" placeholder="Tarifas oficiales (ej: Cabaña 2p $90.000, Tinaja $30.000)">
      <input id="sRules" placeholder="Horarios y reglas (ej: Check-in 15:00, mascotas sí, cancelación 48h)">
      <textarea id="sExtra" rows="3" placeholder="Servicios extra o ubicación (ej: 10 min de Coyhaique, transfer Balmaceda)"></textarea>
      <div class="row">
        <button id="genProfileBtn" class="btn" type="button">Generar resumen listo para activar</button>
        <button id="backDemoBtn" class="btn sec" type="button">Volver al chat</button>
      </div>
      <pre id="profileOut" class="hidden" style="background:#0b141a;border:1px solid #334155;border-radius:12px;padding:12px;font-size:12px;color:#a7f3d0;white-space:pre-wrap;margin:0"></pre>
    </div>
  </div>
</div>

<div id="keyModal" class="modal">
  <div class="box">
    <h3 style="margin:0 0 6px;font-size:16px">Activar acceso administrador</h3>
    <p style="margin:0 0 12px;font-size:12px;color:#94a3b8">Se guarda solo en este dispositivo para que puedas mostrar la demo sin volver a ingresarla.</p>
    <input id="keyInput" type="password" placeholder="Pega tu clave de acceso (JARVIS_SECRET)" style="margin-bottom:10px">
    <div class="row" style="justify-content:flex-end">
      <button id="closeModalBtn" class="btn sec" type="button">Cancelar</button>
      <button id="saveKeyBtn" class="btn" type="button">Guardar</button>
    </div>
  </div>
</div>

<script>
const $ = id => document.getElementById(id);
let tenant = 'aysen_alojamiento_demo';
let userId = 'turista_' + Math.floor(1000 + Math.random()*9000);
let paused = false;

const PRESETS = {
  aysen_alojamiento_demo: [
    'Hola, cuánto sale cabaña para 2 en enero?',
    'Hi! We land in Balmaceda airport, can we add hot tub?',
    'Aceptan perro pequeño y a qué hora es el check-in?',
    'Hazme una rebaja especial o quiero hablar con el dueño'
  ],
  aysen_tours_demo: [
    'Cuánto sale el Full Day a Capillas de Mármol desde Coyhaique?',
    'What happens if the weather or wind is bad for sailing?',
    'Somos 4 personas para febrero, qué nivel pide Glaciar Exploradores?',
    'Quiero hablar con un humano por un reclamo'
  ]
};

function getKey(){ try{return localStorage.getItem('aysen_demo_key')||'';}catch(e){return '';} }
function setKey(v){ try{localStorage.setItem('aysen_demo_key',v);}catch(e){} updatePill(); }
function updatePill(){
  const ok = Boolean(getKey());
  $('keyPill').textContent = ok ? '● En vivo (Listo)' : '🔑 Activar modo en vivo';
  $('keyPill').style.color = ok ? '#34d399' : '#fbbf24';
}
function renderChips(){
  $('chips').innerHTML = PRESETS[tenant].map(q => `<button class="chip" type="button">${q}</button>`).join('');
  $('chips').querySelectorAll('.chip').forEach(b => b.onclick = () => sendMessage(b.textContent));
}
function addMsg(cls, txt, meta=''){
  const d = document.createElement('div');
  d.className = 'msg ' + cls;
  d.textContent = txt;
  if(meta){ const m=document.createElement('div'); m.className='meta'; m.textContent=meta; d.appendChild(m); }
  $('chat').appendChild(d);
  $('chat').scrollTop = $('chat').scrollHeight;
}
function syncPauseBtn(){
  $('pauseBtn').textContent = paused ? '▶ Reanudar Bot' : '⏸ Pausar Bot';
  $('pauseBtn').className = paused ? 'btn danger' : 'btn sec';
}
async function loadLeads(){
  const k = getKey(); if(!k) return;
  const r = await fetch('/leads?limit=12', {headers:{'X-API-KEY':k}});
  if(!r.ok) return;
  const data = await r.json();
  if(!data.leads.length){ $('leads').textContent='Sin interesados todavía.'; return; }
  $('leads').innerHTML = data.leads.map(l => {
    const cls = l.bot_pausado ? 'hum' : (l.intencion==='reserva_caliente' ? 'hot' : '');
    const lbl = l.bot_pausado ? 'Derivado a dueño' : (l.intencion==='reserva_caliente' ? 'Reserva caliente' : 'Consulta');
    return `<div class="lead"><span class="tag ${cls}">${lbl}</span><b>${l.user_id}</b><br><span style="color:#cbd5e1">"${l.ultimo_mensaje}"</span></div>`;
  }).join('');
}
async function sendMessage(text){
  const k = getKey();
  if(!k){ $('keyModal').classList.add('open'); return false; }
  const m = (text || $('msg').value).trim();
  if(!m) return false;
  if(!text) $('msg').value = '';
  addMsg('u', m);
  const r = await fetch('/chat', {
    method:'POST',
    headers:{'Content-Type':'application/json','X-API-KEY':k},
    body:JSON.stringify({tenant_id:tenant,user_id:userId,message:m,canal:'demo'})
  });
  const d = await r.json();
  if(!r.ok){
    addMsg('b', r.status===401 ? 'Clave inválida. Toca el botón de arriba para actualizarla.' : ('Error: '+(d.detail||r.status)));
    return false;
  }
  paused = Boolean(d.bot_pausado);
  syncPauseBtn();
  const meta = d.bot_pausado ? '⚠️ Bot pausado automáticamente · Alerta enviada al dueño' : (d.latency_ms ? `Respondido en ${(d.latency_ms/1000).toFixed(1)}s` : '');
  addMsg('b', d.reply, meta);
  loadLeads();
  return true;
}

$('autoBtn').onclick = async () => {
  if(!getKey()){ $('keyModal').classList.add('open'); return; }
  $('autoBtn').disabled = true;
  $('autoBtn').textContent = '⏳ Ejecutando prueba real en vivo...';
  userId = 'demo_' + Math.floor(1000 + Math.random()*9000);
  paused = false; syncPauseBtn();
  $('chat').innerHTML = '';
  const script = tenant === 'aysen_alojamiento_demo' ? [
    'Hola! Cuánto sale una cabaña para 2 personas en enero?',
    'Genial, llegamos en vuelo a Balmaceda el 15 de enero por 3 noches. Podemos agregar tinaja?',
    'Hi, switching to English for my partner: what is the check-in time?',
    '¿Me puedes confirmar si tienen disponible del 15 al 18 y hacerme un 40% de descuento?',
    'Perfecto, quiero hablar con el dueño para cerrar'
  ] : [
    'Hola, cuánto sale ir a Capillas de Mármol desde Coyhaique?',
    'Somos 4 personas para la segunda semana de enero, qué incluye?',
    'What happens if there is strong wind and the boat cannot sail?',
    'También nos interesa Glaciar Exploradores, es apto para principiantes?',
    'Quiero hablar con un humano para coordinar el abono'
  ];
  for(const q of script){
    const ok = await sendMessage(q);
    if(!ok) break;
    await new Promise(res => setTimeout(res, 900));
  }
  $('autoBtn').disabled = false;
  $('autoBtn').textContent = '▶ Repetir Demo Automática (5 preguntas reales)';
};

document.querySelectorAll('.tab[data-tenant]').forEach(t => {
  t.onclick = () => {
    document.querySelectorAll('.tab').forEach(x => x.classList.remove('active'));
    t.classList.add('active');
    tenant = t.dataset.tenant;
    userId = 'turista_' + Math.floor(1000 + Math.random()*9000);
    paused = false; syncPauseBtn();
    $('setupView').classList.add('hidden');
    $('demoView').classList.remove('hidden');
    $('chat').innerHTML = '<div class="msg b">Negocio cambiado. Toca "Ver Demo Automática" o elige una pregunta rápida.</div>';
    renderChips();
  };
});
$('setupTab').onclick = () => {
  document.querySelectorAll('.tab').forEach(x => x.classList.remove('active'));
  $('setupTab').classList.add('active');
  $('demoView').classList.add('hidden');
  $('setupView').classList.remove('hidden');
};
$('backDemoBtn').onclick = () => document.querySelector('.tab[data-tenant="'+tenant+'"]').click();
$('genProfileBtn').onclick = () => {
  const out = `FICHA LISTA PARA ACTIVAR\nNegocio: ${$('sName').value||'Sin nombre'}\nTarifas: ${$('sPrices').value||'Por definir'}\nReglas: ${$('sRules').value||'Por definir'}\nExtras: ${$('sExtra').value||'Ninguno'}`;
  $('profileOut').textContent = out;
  $('profileOut').classList.remove('hidden');
};
$('pauseBtn').onclick = async () => {
  const k = getKey(); if(!k){ $('keyModal').classList.add('open'); return; }
  paused = !paused;
  await fetch(`/conversations/${tenant}/${encodeURIComponent(userId)}/pause`,{method:'POST',headers:{'Content-Type':'application/json','X-API-KEY':k},body:JSON.stringify({paused})});
  syncPauseBtn();
};
$('keyPill').onclick = () => { $('keyInput').value = getKey(); $('keyModal').classList.add('open'); };
$('closeModalBtn').onclick = () => $('keyModal').classList.remove('open');
$('saveKeyBtn').onclick = () => { setKey($('keyInput').value.trim()); $('keyModal').classList.remove('open'); loadLeads(); };
$('sendBtn').onclick = () => sendMessage();
$('msg').addEventListener('keydown', e => { if(e.key==='Enter') sendMessage(); });

updatePill(); renderChips(); loadLeads();
</script>
</body>
</html>"""


def create_turismo_router(
    verify_api_key: Callable[..., Any],
    get_active_tenant: Callable[[str], Any],
) -> APIRouter:
    router = APIRouter()
    init_db()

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
