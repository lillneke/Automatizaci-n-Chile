from __future__ import annotations

DEMO_HTML = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Patagonia AI · Asistente Comercial para Turismo en Aysén</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap" rel="stylesheet">
<style>
  :root{
    --bg:#060911; --surface:#0d1321; --surface-2:#131b2e;
    --border:rgba(255,255,255,.08); --border-strong:rgba(255,255,255,.15);
    --text:#f8fafc; --muted:#94a3b8; --accent:#10b981; --accent-2:#38bdf8;
    --wa-bg:#0b141a; --wa-in:#1f2c34; --wa-out:#005c4b; --wa-bar:#17212b;
  }
  *{box-sizing:border-box}
  body{margin:0;font-family:'Inter',-apple-system,BlinkMacSystemFont,sans-serif;background:radial-gradient(1200px 600px at 15% -10%,rgba(16,185,129,.12),transparent 55%),radial-gradient(900px 500px at 90% 0%,rgba(56,189,248,.10),transparent 50%),var(--bg);color:var(--text);min-height:100vh;-webkit-font-smoothing:antialiased}
  .wrap{max-width:1080px;margin:0 auto;padding:18px 16px 36px}

  /* Nav */
  .nav{display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between;padding-bottom:16px;border-bottom:1px solid var(--border);margin-bottom:18px}
  .logo{display:flex;align-items:center;gap:11px}
  .logo-mark{width:38px;height:38px;border-radius:12px;background:linear-gradient(135deg,#10b981,#0284c7);display:flex;align-items:center;justify-content:center;font-weight:800;font-family:'Plus Jakarta Sans',sans-serif;font-size:17px;color:#022c22;box-shadow:0 8px 24px rgba(16,185,129,.25)}
  .logo h1{margin:0;font-family:'Plus Jakarta Sans',sans-serif;font-size:18px;font-weight:800;letter-spacing:-.02em}
  .logo p{margin:2px 0 0;font-size:12px;color:var(--muted)}
  .nav-right{display:flex;align-items:center;gap:8px}
  .status-pill{display:inline-flex;align-items:center;gap:7px;padding:7px 13px;border-radius:99px;background:rgba(16,185,129,.10);border:1px solid rgba(16,185,129,.28);color:#6ee7b7;font-size:12px;font-weight:600;cursor:pointer;transition:.2s}
  .status-pill:hover{background:rgba(16,185,129,.18)}
  .dot{width:7px;height:7px;border-radius:50%;background:#10b981;box-shadow:0 0 8px #10b981}

  /* KPI Strip */
  .kpis{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin-bottom:18px}
  @media(min-width:720px){.kpis{grid-template-columns:repeat(4,1fr)}}
  .kpi{background:var(--surface);border:1px solid var(--border);border-radius:16px;padding:13px 15px}
  .kpi-lbl{font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.05em;color:var(--muted)}
  .kpi-val{font-family:'Plus Jakarta Sans',sans-serif;font-size:20px;font-weight:800;margin-top:4px;color:#fff}
  .kpi-sub{font-size:11px;color:#64748b;margin-top:2px}

  /* Vertical Switcher */
  .bar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;margin-bottom:16px}
  .seg{display:inline-flex;background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:4px;gap:4px;flex-wrap:wrap}
  .seg-btn{padding:8px 14px;border-radius:10px;border:none;background:transparent;color:var(--muted);font-size:13px;font-weight:600;cursor:pointer;transition:.2s}
  .seg-btn.active{background:var(--surface-2);color:#fff;box-shadow:0 2px 10px rgba(0,0,0,.35);border:1px solid var(--border-strong)}
  .auto-cta{display:inline-flex;align-items:center;gap:8px;padding:10px 16px;border-radius:12px;border:none;background:linear-gradient(135deg,#10b981,#059669);color:#022c22;font-weight:800;font-size:13px;cursor:pointer;box-shadow:0 8px 22px rgba(16,185,129,.22);transition:.2s}
  .auto-cta:hover{filter:brightness(1.06)}
  .auto-cta:disabled{opacity:.6;cursor:wait}

  /* Main Split */
  .grid{display:grid;grid-template-columns:1fr;gap:16px;align-items:start}
  @media(min-width:860px){.grid{grid-template-columns:1.15fr .85fr}}

  /* WhatsApp Phone Card */
  .wa-shell{background:var(--surface);border:1px solid var(--border-strong);border-radius:22px;overflow:hidden;box-shadow:0 20px 50px rgba(0,0,0,.45)}
  .wa-head{background:var(--wa-bar);padding:13px 16px;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid var(--border)}
  .wa-profile{display:flex;align-items:center;gap:11px}
  .wa-avatar{width:38px;height:38px;border-radius:50%;background:linear-gradient(135deg,#0ea5e9,#10b981);display:flex;align-items:center;justify-content:center;font-size:18px}
  .wa-name{font-weight:700;font-size:14px;display:flex;align-items:center;gap:5px}
  .wa-verified{font-size:11px;color:#38bdf8}
  .wa-state{font-size:11px;color:#34d399;margin-top:1px}
  .wa-body{height:380px;overflow-y:auto;background:var(--wa-bg);padding:14px;display:flex;flex-direction:column;gap:10px}
  .msg{max-width:84%;padding:9px 12px 7px;border-radius:14px;font-size:13.5px;line-height:1.45;white-space:pre-wrap;position:relative;animation:fadeUp .22s ease-out}
  @keyframes fadeUp{from{opacity:0;transform:translateY(5px)}to{opacity:1;transform:translateY(0)}}
  .msg.u{align-self:flex-end;background:var(--wa-out);color:#fff;border-bottom-right-radius:4px}
  .msg.b{align-self:flex-start;background:var(--wa-in);color:#f1f5f9;border-bottom-left-radius:4px;border:1px solid rgba(255,255,255,.04)}
  .msg-foot{display:flex;justify-content:flex-end;align-items:center;gap:5px;margin-top:4px;font-size:10px;color:rgba(255,255,255,.55)}
  .ticks{color:#38bdf8;font-weight:700}
  .wa-chips{background:#0e1720;padding:9px 12px;display:flex;gap:6px;overflow-x:auto;border-top:1px solid var(--border)}
  .chip{flex:0 0 auto;padding:6px 11px;border-radius:99px;border:1px solid var(--border-strong);background:var(--surface);color:#cbd5e1;font-size:11.5px;font-weight:500;cursor:pointer;transition:.15s}
  .chip:hover{border-color:var(--accent);color:#fff}
  .wa-input{background:var(--wa-bar);padding:10px 12px;display:flex;gap:8px;align-items:center}
  .wa-input input{flex:1;background:#0b141a;border:1px solid var(--border-strong);border-radius:99px;padding:10px 15px;color:#fff;font-size:13.5px;outline:none}
  .wa-input input:focus{border-color:var(--accent)}
  .send-btn{width:40px;height:40px;border-radius:50%;border:none;background:var(--accent);color:#022c22;font-weight:800;font-size:16px;cursor:pointer;display:flex;align-items:center;justify-content:center;flex-shrink:0}

  /* Right Owner Panel */
  .panel{display:flex;flex-direction:column;gap:14px}
  .card{background:var(--surface);border:1px solid var(--border);border-radius:18px;padding:16px}
  .card-title{margin:0 0 4px;font-family:'Plus Jakarta Sans',sans-serif;font-size:15px;font-weight:700}
  .card-sub{margin:0 0 12px;font-size:12px;color:var(--muted);line-height:1.45}
  .switch-row{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:12px;border-radius:14px;background:var(--surface-2);border:1px solid var(--border)}
  .switch-btn{padding:8px 13px;border-radius:10px;border:1px solid var(--border-strong);background:#0f172a;color:#e2e8f0;font-size:12px;font-weight:700;cursor:pointer}
  .switch-btn.paused{background:rgba(239,68,68,.18);border-color:rgba(239,68,68,.5);color:#fca5a5}
  .lead-list{display:flex;flex-direction:column;gap:8px;max-height:300px;overflow-y:auto}
  .lead{background:var(--surface-2);border:1px solid var(--border);border-radius:13px;padding:11px 12px}
  .lead-top{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:5px}
  .tag{font-size:10.5px;font-weight:700;padding:3px 8px;border-radius:99px;background:rgba(56,189,248,.14);color:#7dd3fc}
  .tag.hot{background:rgba(16,185,129,.16);color:#6ee7b7}
  .tag.hum{background:rgba(239,68,68,.16);color:#fca5a5}
  .lead-msg{font-size:12.5px;color:#e2e8f0;line-height:1.4}
  .lead-who{font-size:11px;color:var(--muted)}

  /* Setup Tab */
  .form-grid{display:grid;gap:12px}
  .field label{display:block;font-size:12px;font-weight:600;color:#cbd5e1;margin-bottom:5px}
  .field input,.field select,.field textarea{width:100%;background:#090d16;border:1px solid var(--border-strong);border-radius:12px;padding:11px 13px;color:#fff;font-size:13.5px;font-family:inherit}
  .btn-primary{padding:11px 16px;border-radius:12px;border:none;background:linear-gradient(135deg,#10b981,#059669);color:#022c22;font-weight:800;font-size:13px;cursor:pointer}
  .btn-ghost{padding:11px 16px;border-radius:12px;border:1px solid var(--border-strong);background:transparent;color:#cbd5e1;font-weight:600;font-size:13px;cursor:pointer}

  /* Modal */
  .modal{position:fixed;inset:0;background:rgba(3,7,18,.82);backdrop-filter:blur(6px);display:none;align-items:center;justify-content:center;padding:16px;z-index:60}
  .modal.open{display:flex}
  .modal-box{background:var(--surface);border:1px solid var(--border-strong);border-radius:20px;padding:20px;max-width:400px;width:100%}
  .hidden{display:none}
</style>
</head>
<body>
<div class="wrap">
  <header class="nav">
    <div class="logo">
      <div class="logo-mark">PA</div>
      <div>
        <h1>Patagonia AI · Turismo Aysén</h1>
        <p>Asistente comercial 24/7 para alojamientos, tours y transfers</p>
      </div>
    </div>
    <div class="nav-right">
      <button id="keyPill" class="status-pill" type="button"><span class="dot"></span><span id="keyPillTxt">Conectado</span></button>
    </div>
  </header>

  <section class="kpis">
    <div class="kpi"><div class="kpi-lbl">Tiempo de respuesta</div><div id="kpiLatency" class="kpi-val">1.4 s</div><div class="kpi-sub">Atención inmediata 24/7</div></div>
    <div class="kpi"><div class="kpi-lbl">Idiomas nativos</div><div class="kpi-val">ES · EN · PT</div><div class="kpi-sub">Detecta idioma al instante</div></div>
    <div class="kpi"><div class="kpi-lbl">Interesados capturados</div><div id="kpiLeads" class="kpi-val">0</div><div class="kpi-sub">Guardados en tiempo real</div></div>
    <div class="kpi"><div class="kpi-lbl">Control humano</div><div id="kpiGuard" class="kpi-val" style="color:#34d399">Activo</div><div class="kpi-sub">Deriva reclamos al dueño</div></div>
  </section>

  <div class="bar">
    <div class="seg">
      <button class="seg-btn active" data-tenant="aysen_alojamiento_demo" type="button">🏡 Alojamiento</button>
      <button class="seg-btn" data-tenant="aysen_tours_demo" type="button">🚤 Tours &amp; Navegación</button>
      <button id="setupTab" class="seg-btn" type="button">✨ Activar mi negocio</button>
    </div>
    <button id="autoBtn" class="auto-cta" type="button">▶ Simulación real (5 consultas)</button>
  </div>

  <main id="demoView" class="grid">
    <section class="wa-shell">
      <div class="wa-head">
        <div class="wa-profile">
          <div id="waAvatar" class="wa-avatar">🏡</div>
          <div>
            <div class="wa-name"><span id="waBizName">Cabañas &amp; Lodge Patagonia Aysén</span> <span class="wa-verified">✔</span></div>
            <div id="waState" class="wa-state">en línea · responde al instante</div>
          </div>
        </div>
      </div>
      <div id="chat" class="wa-body"></div>
      <div id="chips" class="wa-chips"></div>
      <div class="wa-input">
        <input id="msg" placeholder="Escribe como un turista (ES, EN o PT)...">
        <button id="sendBtn" class="send-btn" type="button" aria-label="Enviar">➤</button>
      </div>
    </section>

    <aside class="panel">
      <div class="card">
        <h3 class="card-title">Control del dueño en tiempo real</h3>
        <p class="card-sub">Si un pasajero pide un descuento especial, reclama o solicita hablar contigo, el asistente se pausa solo y te avisa.</p>
        <div class="switch-row">
          <div>
            <div id="modeTitle" style="font-size:13px;font-weight:700">Asistente activo 24/7</div>
            <div id="modeSub" style="font-size:11px;color:var(--muted)">Respondiendo consultas y capturando reservas</div>
          </div>
          <button id="pauseBtn" class="switch-btn" type="button">Pausar</button>
        </div>
      </div>

      <div class="card">
        <h3 class="card-title">Interesados recientes</h3>
        <p class="card-sub">Cada consulta queda clasificada para que solo confirmes disponibilidad y cobres el abono.</p>
        <div id="leads" class="lead-list">
          <div style="font-size:12.5px;color:var(--muted)">Toca "Simulación real" o envía una consulta para ver los interesados aquí.</div>
        </div>
      </div>
    </aside>
  </main>

  <section id="setupView" class="card hidden">
    <h3 class="card-title" style="font-size:17px">Activa tu negocio turístico en 2 minutos</h3>
    <p class="card-sub">Sin conocimientos técnicos. Completa los datos oficiales de tu servicio y obtén la ficha lista para conectar a tu WhatsApp Business.</p>
    <div class="form-grid">
      <div class="field"><label>Tipo de servicio en Aysén</label>
        <select id="sType">
          <option>Alojamiento (Cabañas / Lodge / Hotel)</option>
          <option>Tours &amp; Navegación (Capillas de Mármol / Glaciares)</option>
          <option>Transfer Balmaceda / Rent-a-Car 4x4</option>
          <option>Pesca con Mosca / Turismo Aventura</option>
        </select>
      </div>
      <div class="field"><label>Nombre del negocio</label><input id="sName" placeholder="Ej: Cabañas Río Baker Patagonia"></div>
      <div class="field"><label>Tarifas oficiales de temporada</label><input id="sPrices" placeholder="Ej: Cabaña 2p $95.000, Tinaja $35.000, Transfer $45.000"></div>
      <div class="field"><label>Horarios, políticas y condiciones climáticas</label><textarea id="sRules" rows="2" placeholder="Ej: Check-in 15:00, mascotas pequeñas sí, zarpes sujetos a Armada"></textarea></div>
      <div style="display:flex;gap:10px;flex-wrap:wrap">
        <button id="genProfileBtn" class="btn-primary" type="button">Generar ficha oficial</button>
        <button id="backDemoBtn" class="btn-ghost" type="button">Volver a la demo</button>
      </div>
      <pre id="profileOut" class="hidden" style="background:#090d16;border:1px solid var(--border-strong);border-radius:12px;padding:13px;font-size:12px;color:#6ee7b7;white-space:pre-wrap;margin:0"></pre>
    </div>
  </section>
</div>

<div id="keyModal" class="modal">
  <div class="modal-box">
    <h3 class="card-title" style="font-size:16px">Acceso de demostración</h3>
    <p class="card-sub">Ingresa tu clave una sola vez. Se guarda localmente en este navegador para tus presentaciones.</p>
    <div class="field" style="margin-bottom:12px"><input id="keyInput" type="password" placeholder="Clave de acceso"></div>
    <div style="display:flex;justify-content:flex-end;gap:8px">
      <button id="closeModalBtn" class="btn-ghost" type="button">Cancelar</button>
      <button id="saveKeyBtn" class="btn-primary" type="button">Activar</button>
    </div>
  </div>
</div>

<script>
const $ = id => document.getElementById(id);
let tenant = 'aysen_alojamiento_demo';
let userId = 'turista_' + Math.floor(1000 + Math.random()*9000);
let paused = false;

const BIZ = {
  aysen_alojamiento_demo: {
    name: 'Cabañas & Lodge Patagonia Aysén',
    avatar: '🏡',
    welcome: '¡Hola! Bienvenido a Cabañas & Lodge Patagonia Aysén. Pregúntame por tarifas, disponibilidad, tinaja o transfer desde Balmaceda — o toca "Simulación real" arriba.',
    chips: [
      '¿Cuánto sale cabaña para 2 en enero?',
      'Hi! Transfer from Balmaceda + hot tub?',
      '¿Aceptan mascotas y hora de check-in?',
      'Quiero hablar con el dueño'
    ],
    script: [
      'Hola! Cuánto sale una cabaña para 2 personas en enero?',
      'Genial, llegamos en vuelo a Balmaceda el 15 de enero por 3 noches. Podemos agregar tinaja?',
      'Hi! My partner speaks English: what is the check-in time?',
      '¿Me haces un 40% de descuento y me confirmas disponibilidad ahora?',
      'Perfecto, quiero hablar con el dueño para coordinar el abono'
    ]
  },
  aysen_tours_demo: {
    name: 'Expediciones & Navegación Aysén',
    avatar: '🚤',
    welcome: '¡Hola! Bienvenido a Expediciones Aysén. Te ayudo con Capillas de Mármol, Glaciar Exploradores y salidas desde Coyhaique o Puerto Tranquilo.',
    chips: [
      '¿Cuánto sale Capillas de Mármol desde Coyhaique?',
      'What if wind cancels the boat tour?',
      'Nivel físico para Glaciar Exploradores',
      'Quiero hablar con un humano'
    ],
    script: [
      'Hola, cuánto sale el Full Day a Capillas de Mármol desde Coyhaique?',
      'Somos 4 personas para la segunda semana de enero, qué incluye?',
      'What happens if strong wind cancels the sailing?',
      'También queremos hacer Glaciar Exploradores, es apto para principiantes?',
      'Quiero hablar con un humano para reservar'
    ]
  }
};

function nowHHMM(){ const d=new Date(); return d.toTimeString().slice(0,5); }
function getKey(){ try{return localStorage.getItem('aysen_demo_key')||'';}catch(e){return '';} }
function setKey(v){ try{localStorage.setItem('aysen_demo_key',v);}catch(e){} syncKeyUI(); }
function syncKeyUI(){
  const ok = Boolean(getKey());
  $('keyPillTxt').textContent = ok ? 'En vivo' : 'Activar demo';
}
function addMsg(cls, txt){
  const d = document.createElement('div');
  d.className = 'msg ' + cls;
  const body = document.createElement('div');
  body.textContent = txt;
  const foot = document.createElement('div');
  foot.className = 'msg-foot';
  foot.innerHTML = `<span>${nowHHMM()}</span>` + (cls==='u' ? '<span class="ticks">✓✓</span>' : '');
  d.appendChild(body); d.appendChild(foot);
  $('chat').appendChild(d);
  $('chat').scrollTop = $('chat').scrollHeight;
}
function syncPauseUI(){
  $('pauseBtn').textContent = paused ? 'Reanudar' : 'Pausar';
  $('pauseBtn').className = paused ? 'switch-btn paused' : 'switch-btn';
  $('modeTitle').textContent = paused ? 'Bot pausado · Modo humano' : 'Asistente activo 24/7';
  $('modeSub').textContent = paused ? 'El dueño tomó el control de esta conversación' : 'Respondiendo consultas y capturando reservas';
  $('kpiGuard').textContent = paused ? 'Derivado' : 'Activo';
  $('kpiGuard').style.color = paused ? '#fbbf24' : '#34d399';
}
function renderTenant(){
  const b = BIZ[tenant];
  $('waAvatar').textContent = b.avatar;
  $('waBizName').textContent = b.name;
  $('chat').innerHTML = '';
  addMsg('b', b.welcome);
  $('chips').innerHTML = b.chips.map(c => `<button class="chip" type="button">${c}</button>`).join('');
  $('chips').querySelectorAll('.chip').forEach(btn => btn.onclick = () => sendMessage(btn.textContent));
}
async function loadLeads(){
  const k = getKey(); if(!k) return;
  const r = await fetch('/leads?limit=15', {headers:{'X-API-KEY':k}});
  if(!r.ok) return;
  const data = await r.json();
  $('kpiLeads').textContent = String(data.count || 0);
  if(!data.leads.length){ $('leads').innerHTML='<div style="font-size:12.5px;color:var(--muted)">Sin interesados todavía.</div>'; return; }
  $('leads').innerHTML = data.leads.map(l => {
    const cls = l.bot_pausado ? 'hum' : (l.intencion==='reserva_caliente' ? 'hot' : '');
    const lbl = l.bot_pausado ? 'Derivado a dueño' : (l.intencion==='reserva_caliente' ? 'Reserva caliente' : 'Consulta');
    return `<div class="lead"><div class="lead-top"><span class="tag ${cls}">${lbl}</span><span class="lead-who">${l.user_id}</span></div><div class="lead-msg">"${l.ultimo_mensaje}"</div></div>`;
  }).join('');
}
async function sendMessage(text){
  const k = getKey();
  if(!k){ $('keyModal').classList.add('open'); return false; }
  const m = (text || $('msg').value).trim();
  if(!m) return false;
  if(!text) $('msg').value = '';
  addMsg('u', m);
  $('waState').textContent = 'escribiendo...';
  const r = await fetch('/chat', {
    method:'POST',
    headers:{'Content-Type':'application/json','X-API-KEY':k},
    body:JSON.stringify({tenant_id:tenant,user_id:userId,message:m,canal:'demo'})
  });
  $('waState').textContent = 'en línea · responde al instante';
  const d = await r.json();
  if(!r.ok){
    addMsg('b', r.status===401 ? 'Acceso expirado. Toca "En vivo" arriba a la derecha para actualizar tu clave.' : 'Error temporal, intenta de nuevo.');
    return false;
  }
  if(d.latency_ms) $('kpiLatency').textContent = (d.latency_ms/1000).toFixed(1) + ' s';
  paused = Boolean(d.bot_pausado);
  syncPauseUI();
  addMsg('b', d.reply);
  loadLeads();
  return true;
}

$('autoBtn').onclick = async () => {
  if(!getKey()){ $('keyModal').classList.add('open'); return; }
  $('autoBtn').disabled = true;
  $('autoBtn').textContent = '⏳ Simulando conversaciones...';
  userId = 'pasajero_' + Math.floor(1000 + Math.random()*9000);
  paused = false; syncPauseUI();
  $('chat').innerHTML = '';
  for(const q of BIZ[tenant].script){
    const ok = await sendMessage(q);
    if(!ok) break;
    await new Promise(res => setTimeout(res, 950));
  }
  $('autoBtn').disabled = false;
  $('autoBtn').textContent = '▶ Repetir simulación (5 consultas)';
};

document.querySelectorAll('.seg-btn[data-tenant]').forEach(btn => {
  btn.onclick = () => {
    document.querySelectorAll('.seg-btn').forEach(x => x.classList.remove('active'));
    btn.classList.add('active');
    tenant = btn.dataset.tenant;
    userId = 'turista_' + Math.floor(1000 + Math.random()*9000);
    paused = false; syncPauseUI();
    $('setupView').classList.add('hidden');
    $('demoView').classList.remove('hidden');
    $('autoBtn').classList.remove('hidden');
    renderTenant();
  };
});
$('setupTab').onclick = () => {
  document.querySelectorAll('.seg-btn').forEach(x => x.classList.remove('active'));
  $('setupTab').classList.add('active');
  $('demoView').classList.add('hidden');
  $('autoBtn').classList.add('hidden');
  $('setupView').classList.remove('hidden');
};
$('backDemoBtn').onclick = () => document.querySelector('.seg-btn[data-tenant="'+tenant+'"]').click();
$('genProfileBtn').onclick = () => {
  const txt = `FICHA OFICIAL PATAGONIA AI\\nVertical: ${$('sType').value}\\nNegocio: ${$('sName').value||'Por definir'}\\nTarifas: ${$('sPrices').value||'Por definir'}\\nReglas: ${$('sRules').value||'Por definir'}`;
  $('profileOut').textContent = txt;
  $('profileOut').classList.remove('hidden');
};
$('pauseBtn').onclick = async () => {
  const k = getKey(); if(!k){ $('keyModal').classList.add('open'); return; }
  paused = !paused;
  await fetch(`/conversations/${tenant}/${encodeURIComponent(userId)}/pause`,{method:'POST',headers:{'Content-Type':'application/json','X-API-KEY':k},body:JSON.stringify({paused})});
  syncPauseUI();
};
$('keyPill').onclick = () => { $('keyInput').value = getKey(); $('keyModal').classList.add('open'); };
$('closeModalBtn').onclick = () => $('keyModal').classList.remove('open');
$('saveKeyBtn').onclick = () => { setKey($('keyInput').value.trim()); $('keyModal').classList.remove('open'); loadLeads(); };
$('sendBtn').onclick = () => sendMessage();
$('msg').addEventListener('keydown', e => { if(e.key==='Enter') sendMessage(); });

syncKeyUI(); syncPauseUI(); renderTenant(); loadLeads();
</script>
</body>
</html>"""
