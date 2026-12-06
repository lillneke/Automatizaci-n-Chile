from __future__ import annotations

DEMO_HTML = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Australis · Turismo Onix Patagonia &amp; Operadores de Aysén</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  :root{
    --paper:#FAF8F4; --card:#FFFFFF; --subtle:#F3EFE8;
    --ink:#1C1A17; --muted:#635E56; --line:rgba(28,26,23,.10); --line-strong:rgba(28,26,23,.18);
    --forest:#1B4332; --forest-hover:#143326; --forest-soft:#EBF3EE;
    --amber:#9A3412; --amber-soft:#FEF3C7;
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--paper);color:var(--ink);font-family:'Inter',-apple-system,BlinkMacSystemFont,sans-serif;line-height:1.55;-webkit-font-smoothing:antialiased}
  .wrap{max-width:1140px;margin:0 auto;padding:24px 18px 56px}
  .nav{display:flex;align-items:center;justify-content:space-between;gap:12px;padding-bottom:18px;border-bottom:1px solid var(--line);margin-bottom:28px}
  .brand{display:flex;align-items:baseline;gap:10px}
  .brand-word{font-family:'Instrument Serif',Georgia,serif;font-size:26px;color:var(--ink)}
  .brand-loc{font-size:12px;color:var(--muted);font-weight:500}
  .btn-text{background:none;border:1px solid var(--line-strong);color:var(--ink);padding:8px 13px;border-radius:10px;font-size:12.5px;font-weight:600;cursor:pointer;display:inline-flex;align-items:center;gap:7px}
  .btn-text:hover{background:var(--subtle)}
  .dot{width:7px;height:7px;border-radius:50%;background:var(--forest)}
  .dot.off{background:#B45309}

  .hero{display:grid;grid-template-columns:1fr;gap:22px;margin-bottom:26px;align-items:end}
  @media(min-width:860px){.hero{grid-template-columns:1.35fr .65fr}}
  .eyebrow{font-size:11.5px;font-weight:600;text-transform:uppercase;letter-spacing:.09em;color:var(--forest);margin-bottom:8px}
  .hero h1{margin:0;font-family:'Instrument Serif',Georgia,serif;font-size:clamp(32px,4.8vw,48px);line-height:1.08;font-weight:400;letter-spacing:-.02em}
  .hero p{margin:12px 0 0;font-size:14.5px;color:var(--muted);max-width:610px}
  .hero-stats{display:grid;grid-template-columns:1fr 1fr;gap:12px;border-top:1px solid var(--line);padding-top:14px}
  .stat-num{font-family:'Instrument Serif',Georgia,serif;font-size:30px;line-height:1}
  .stat-cap{font-size:11.5px;color:var(--muted);margin-top:4px}

  .toolbar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;margin-bottom:18px}
  .tabs{display:inline-flex;gap:4px;background:var(--subtle);padding:4px;border-radius:12px;border:1px solid var(--line);flex-wrap:wrap}
  .tab{border:none;background:transparent;color:var(--muted);padding:8px 14px;border-radius:9px;font-size:13px;font-weight:600;cursor:pointer}
  .tab.active{background:var(--card);color:var(--ink);box-shadow:0 1px 3px rgba(0,0,0,.06)}
  .btn-primary{background:var(--forest);color:#FAF8F4;border:none;padding:10px 16px;border-radius:10px;font-size:13px;font-weight:600;cursor:pointer;display:inline-flex;align-items:center;gap:8px}
  .btn-primary:hover{background:var(--forest-hover)}
  .btn-primary:disabled{opacity:.6;cursor:wait}

  .grid{display:grid;grid-template-columns:1fr;gap:20px;align-items:start}
  @media(min-width:900px){.grid{grid-template-columns:1.18fr .82fr}}

  .chat-card,.card{background:var(--card);border:1px solid var(--line);border-radius:16px}
  .chat-card{overflow:hidden}
  .card{padding:18px}
  .chat-head{padding:14px 18px;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between}
  .biz-row{display:flex;align-items:center;gap:11px}
  .biz-mono{width:36px;height:36px;border-radius:10px;background:var(--forest-soft);color:var(--forest);display:flex;align-items:center;justify-content:center;font-family:'Instrument Serif',serif;font-size:19px}
  .biz-name{font-size:14px;font-weight:600}
  .biz-status{font-size:11.5px;color:var(--forest)}
  .lang-badge{font-size:11px;font-weight:600;color:var(--muted);border:1px solid var(--line);padding:4px 9px;border-radius:99px}

  .chat-body{height:375px;overflow-y:auto;padding:18px;background:#F7F5F0;display:flex;flex-direction:column;gap:10px}
  .msg{max-width:85%;padding:10px 14px;border-radius:14px;font-size:13.5px;line-height:1.5;white-space:pre-wrap}
  .msg.u{align-self:flex-end;background:var(--forest);color:#FAF8F4;border-bottom-right-radius:4px}
  .msg.b{align-self:flex-start;background:var(--card);color:var(--ink);border:1px solid var(--line);border-bottom-left-radius:4px}
  .msg-meta{font-size:10px;margin-top:4px;opacity:.65;text-align:right}
  .prompts{padding:10px 14px;border-top:1px solid var(--line);display:flex;gap:7px;overflow-x:auto}
  .prompt-chip{flex:0 0 auto;background:var(--paper);border:1px solid var(--line-strong);color:var(--ink);padding:6px 11px;border-radius:99px;font-size:12px;cursor:pointer}
  .prompt-chip:hover{border-color:var(--forest);background:var(--forest-soft)}
  .chat-input{padding:12px 14px;border-top:1px solid var(--line);display:flex;gap:8px}
  .chat-input input{flex:1;border:1px solid var(--line-strong);background:var(--paper);border-radius:10px;padding:10px 13px;font-size:13.5px;color:var(--ink);outline:none}

  .side{display:flex;flex-direction:column;gap:16px}
  .card h3{margin:0 0 4px;font-size:14.5px;font-weight:600}
  .card-desc{margin:0 0 12px;font-size:12.5px;color:var(--muted)}
  .ecom-grid{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin-bottom:12px}
  .field label{display:block;font-size:11.5px;font-weight:600;color:var(--muted);margin-bottom:4px}
  .field input,.field select,.field textarea{width:100%;background:var(--paper);border:1px solid var(--line-strong);border-radius:9px;padding:9px 11px;font-size:13px;color:var(--ink);font-family:inherit}
  .total-bar{display:flex;align-items:center;justify-content:space-between;background:var(--forest-soft);border:1px solid rgba(27,67,50,.18);border-radius:12px;padding:11px 13px;margin-bottom:10px}
  .total-num{font-family:'Instrument Serif',serif;font-size:26px;color:var(--forest);line-height:1}
  .metrics-row{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:12px}
  .metric-box{background:var(--paper);border:1px solid var(--line);border-radius:11px;padding:10px 12px}
  .metric-k{font-size:11px;color:var(--muted)}
  .metric-v{font-family:'Instrument Serif',serif;font-size:22px;line-height:1.1;margin-top:2px}
  .control-box{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:11px 12px;border-radius:12px;background:var(--subtle);border:1px solid var(--line)}
  .btn-outline{background:var(--card);border:1px solid var(--line-strong);color:var(--ink);padding:7px 12px;border-radius:9px;font-size:12px;font-weight:600;cursor:pointer}
  .btn-outline.paused{background:var(--amber-soft);border-color:#F59E0B;color:var(--amber)}
  .leads{display:flex;flex-direction:column;gap:8px;max-height:220px;overflow-y:auto}
  .lead{padding:10px 12px;border-radius:11px;background:var(--paper);border:1px solid var(--line)}
  .lead-top{display:flex;align-items:center;justify-content:space-between;margin-bottom:3px}
  .pill{font-size:10.5px;font-weight:600;padding:2px 8px;border-radius:99px;background:var(--subtle);color:var(--muted)}
  .pill.hot{background:var(--forest-soft);color:var(--forest)}
  .pill.hum{background:var(--amber-soft);color:var(--amber)}

  .foot{margin-top:32px;padding-top:16px;border-top:1px solid var(--line);display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px;font-size:12px;color:var(--muted)}
  .modal{position:fixed;inset:0;background:rgba(28,26,23,.48);backdrop-filter:blur(4px);display:none;align-items:center;justify-content:center;padding:16px;z-index:60}
  .modal.open{display:flex}
  .modal-card{background:var(--card);border:1px solid var(--line-strong);border-radius:16px;padding:22px;max-width:390px;width:100%}
  .hidden{display:none}
</style>
</head>
<body>
<div class="wrap">
  <header class="nav">
    <div class="brand">
      <span class="brand-word">Australis</span>
      <span class="brand-loc">Aysén · Patagonia Chilena</span>
    </div>
    <button id="keyBtn" class="btn-text" type="button">
      <span id="keyDot" class="dot off"></span>
      <span id="keyTxt">Activar sesión</span>
    </button>
  </header>

  <section class="hero">
    <div>
      <div class="eyebrow">Caso real activo · Turismo Onix Patagonia (Cochrane)</div>
      <h1>Cotización, atención comercial y seguimiento real desde la Patagonia.</h1>
      <p>Plataforma multi-empresa para operadores de Aysén: cotizador personalizado con tarifas oficiales, atención 24/7 en español, inglés y portugués, y reporte periódico de interesados.</p>
    </div>
    <div class="hero-stats">
      <div><div class="stat-num">2010</div><div class="stat-cap">Pioneros en Glaciar Calluqueo · SERNATUR</div></div>
      <div><div class="stat-num">0%</div><div class="stat-cap">Anticipo en Turismo Onix · Pago el día del tour</div></div>
    </div>
  </section>

  <div class="toolbar">
    <div class="tabs">
      <button class="tab active" data-tenant="turismo_onix_patagonia" type="button">Turismo Onix Patagonia</button>
      <button class="tab" data-tenant="aysen_alojamiento_demo" type="button">Alojamiento &amp; Lodge</button>
      <button id="setupTab" class="tab" type="button">Registrar empresa</button>
    </div>
    <button id="autoBtn" class="btn-primary" type="button">
      <svg width="13" height="13" viewBox="0 0 24 24" fill="currentColor"><polygon points="5 3 19 12 5 21 5 3"/></svg>
      <span>Ejecutar demostración guiada</span>
    </button>
  </div>

  <main id="demoView" class="grid">
    <section class="chat-card">
      <div class="chat-head">
        <div class="biz-row">
          <div id="bizMono" class="biz-mono">O</div>
          <div>
            <div id="bizName" class="biz-name">Turismo Onix Patagonia</div>
            <div id="bizState" class="biz-status">Cochrane · Tarifas oficiales 2026</div>
          </div>
        </div>
        <span class="lang-badge">ES · EN · PT</span>
      </div>
      <div id="chat" class="chat-body"></div>
      <div id="prompts" class="prompts"></div>
      <div class="chat-input">
        <input id="msg" placeholder="Consulta como pasajero (español, inglés o portugués)...">
        <button id="sendBtn" class="btn-primary" type="button">Enviar</button>
      </div>
    </section>

    <aside class="side">
      <!-- Cotizador E-commerce Real Turismo Onix -->
      <div id="onixEcom" class="card">
        <h3>Cotizador oficial · Glaciar Calluqueo</h3>
        <p class="card-desc">Valores 2026 IVA incluido. Sin anticipo: se paga el día de la excursión antes de salir.</p>
        <div class="ecom-grid">
          <div class="field"><label>Excursión</label>
            <select id="qTour">
              <option value="frente">Frente del Glaciar (5h · mín 2)</option>
              <option value="laguna">Laguna Andina (7h · mín 3)</option>
            </select>
          </div>
          <div class="field"><label>Transporte Cochrane</label>
            <select id="qTrans">
              <option value="con">Con transporte (hasta 25 km)</option>
              <option value="sin">Sin transporte (llegada propia)</option>
            </select>
          </div>
          <div class="field"><label>Pasajeros</label><input id="qPax" type="number" min="1" max="20" value="2"></div>
          <div class="field"><label>Fecha estimada</label><input id="qDate" type="date" value="2027-01-15"></div>
        </div>
        <div class="total-bar">
          <div>
            <div style="font-size:11px;color:var(--muted)">Total estimado (IVA incluido)</div>
            <div id="qMinWarn" style="font-size:11px;color:var(--amber)"></div>
          </div>
          <div id="qTotal" class="total-num">$220.000</div>
        </div>
        <button id="sendQuoteBtn" class="btn-primary" style="width:100%;justify-content:center" type="button">Enviar cotización al asistente</button>
      </div>

      <!-- Control y Seguimiento Periódico -->
      <div class="card">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:10px">
          <h3 style="margin:0">Seguimiento en vivo</h3>
          <button id="csvBtn" class="btn-outline" type="button">Exportar CSV</button>
        </div>
        <div class="metrics-row">
          <div class="metric-box"><div class="metric-k">Última respuesta</div><div id="mLatency" class="metric-v">—</div></div>
          <div class="metric-box"><div class="metric-k">Registros</div><div id="mLeads" class="metric-v">—</div></div>
        </div>
        <div class="control-box" style="margin-bottom:12px">
          <div>
            <div id="modeTitle" style="font-size:13px;font-weight:600">Asistente activo</div>
            <div id="modeSub" style="font-size:11px;color:var(--muted)">Derivación automática en reclamos o descuentos</div>
          </div>
          <button id="pauseBtn" class="btn-outline" type="button">Pausar</button>
        </div>
        <div id="leads" class="leads"><div style="font-size:12px;color:var(--muted)">Sin registros en esta sesión.</div></div>
      </div>
    </aside>
  </main>

  <section id="setupView" class="card hidden">
    <h3>Registrar una nueva empresa en Australis</h3>
    <p class="card-desc">Completa los datos oficiales del operador para generar su configuración multi-empresa y cotizador.</p>
    <div style="display:grid;gap:12px;max-width:660px">
      <div class="field"><label>Rubro turístico</label>
        <select id="sType"><option>Excursiones y Navegación</option><option>Alojamiento (Cabañas / Lodge)</option><option>Transfer Balmaceda / 4x4</option><option>Pesca con Mosca</option></select>
      </div>
      <div class="field"><label>Nombre comercial</label><input id="sName" placeholder="Ej: Lodge Río Baker"></div>
      <div class="field"><label>Tarifas oficiales</label><input id="sPrices" placeholder="Ej: Excursión $110.000 con transporte / $90.000 sin transporte"></div>
      <div class="field"><label>Políticas, mínimos y seguridad</label><textarea id="sRules" rows="3" placeholder="Ej: Mínimo 2 pasajeros, sin anticipo, ficha Decreto N°222"></textarea></div>
      <div style="display:flex;gap:10px">
        <button id="genProfileBtn" class="btn-primary" type="button">Generar ficha</button>
        <button id="backDemoBtn" class="btn-text" type="button">Volver</button>
      </div>
      <pre id="profileOut" class="hidden" style="background:var(--paper);border:1px solid var(--line-strong);border-radius:12px;padding:13px;font-size:12px;color:var(--forest);white-space:pre-wrap;margin:0"></pre>
    </div>
  </section>

  <footer class="foot">
    <span>Australis · Tecnología comercial hecha en la Región de Aysén</span>
    <span>Turismo Onix Patagonia · Cochrane · SERNATUR · Decreto N°222</span>
  </footer>
</div>

<div id="keyModal" class="modal">
  <div class="modal-card">
    <h3 style="margin:0 0 6px;font-size:16px">Activar sesión</h3>
    <p class="card-desc">Ingresa tu clave una sola vez. Se guarda únicamente en este dispositivo.</p>
    <div class="field" style="margin-bottom:14px"><input id="keyInput" type="password" placeholder="Clave de acceso"></div>
    <div style="display:flex;justify-content:flex-end;gap:8px">
      <button id="closeModalBtn" class="btn-text" type="button">Cancelar</button>
      <button id="saveKeyBtn" class="btn-primary" type="button">Activar</button>
    </div>
  </div>
</div>

<script>
const $ = id => document.getElementById(id);
let tenant = 'turismo_onix_patagonia';
let userId = 'pasajero_' + Math.floor(1000 + Math.random()*9000);
let paused = false;
let cachedLeads = [];

const BIZ = {
  turismo_onix_patagonia: {
    mono: 'O',
    name: 'Turismo Onix Patagonia',
    sub: 'Cochrane · Glaciar Calluqueo · Tarifas 2026',
    welcome: 'Hola, bienvenido a Turismo Onix Patagonia en Cochrane. Puedes usar el cotizador del costado o preguntarme por Frente del Glaciar, Laguna Andina, transporte y requisitos.',
    chips: [
      '¿Diferencia entre Frente del Glaciar y Laguna Andina?',
      'Hi! Do we need a deposit for 3 people in January?',
      '¿Qué pasa si hay mal clima en el lago Calluqueo?',
      'Quiero hablar directo con Richard'
    ],
    script: [
      'Hola! Somos 3 personas en Cochrane el 20 de enero. Qué diferencia hay entre Frente del Glaciar y Laguna Andina?',
      'Queremos Laguna Andina con transporte desde Cochrane, cuánto saldría en total?',
      'Hi! Switching to English: do we need to pay a deposit now, and what if the weather cancels the boat?',
      '¿Nos pueden hacer un 30% de descuento por ser 3?',
      'Perfecto, prefiero hablar directo con Richard para confirmar'
    ]
  },
  aysen_alojamiento_demo: {
    mono: 'C',
    name: 'Cabañas & Lodge Patagonia Aysén',
    sub: 'Coyhaique · Carretera Austral',
    welcome: 'Bienvenido a Cabañas & Lodge Patagonia Aysén. Consulta tarifas de temporada, tinaja caliente o transfer desde Aeropuerto Balmaceda.',
    chips: [
      '¿Tarifa cabaña para 2 personas en enero?',
      'Hi! Transfer from Balmaceda airport + hot tub?',
      '¿Aceptan mascotas y hora de check-in?',
      'Quiero hablar con el dueño'
    ],
    script: [
      'Hola, cuál es la tarifa de cabaña para 2 personas en enero?',
      'Llegamos en vuelo a Balmaceda el 15 de enero por 3 noches, podemos sumar tinaja?',
      'Hi! What is the check-in time?',
      'Quiero hablar con el dueño para confirmar'
    ]
  }
};

function hhmm(){ return new Date().toTimeString().slice(0,5); }
function getKey(){ try{return localStorage.getItem('aysen_demo_key')||'';}catch(e){return '';} }
function setKey(v){ try{localStorage.setItem('aysen_demo_key',v);}catch(e){} syncKeyUI(); }
function syncKeyUI(){
  const ok = Boolean(getKey());
  $('keyDot').className = ok ? 'dot' : 'dot off';
  $('keyTxt').textContent = ok ? 'Sesión activa' : 'Activar sesión';
}
function updateQuote(){
  const tour = $('qTour').value, trans = $('qTrans').value;
  const pax = Math.max(1, parseInt($('qPax').value||'1', 10));
  const unit = tour==='frente' ? (trans==='con'?110000:90000) : (trans==='con'?160000:140000);
  const minPax = tour==='frente' ? 2 : 3;
  $('qTotal').textContent = '$' + (unit * pax).toLocaleString('es-CL');
  $('qMinWarn').textContent = pax < minPax ? `Mínimo requerido: ${minPax} pasajeros` : `${pax} × $${unit.toLocaleString('es-CL')} CLP`;
}
function addMsg(cls, txt){
  const d = document.createElement('div'); d.className = 'msg ' + cls;
  const b = document.createElement('div'); b.textContent = txt;
  const m = document.createElement('div'); m.className = 'msg-meta'; m.textContent = hhmm();
  d.appendChild(b); d.appendChild(m);
  $('chat').appendChild(d); $('chat').scrollTop = $('chat').scrollHeight;
}
function syncPauseUI(){
  $('pauseBtn').textContent = paused ? 'Reanudar' : 'Pausar';
  $('pauseBtn').className = paused ? 'btn-outline paused' : 'btn-outline';
  $('modeTitle').textContent = paused ? 'Asistente pausado (modo humano)' : 'Asistente activo';
}
function renderTenant(){
  const b = BIZ[tenant];
  $('bizMono').textContent = b.mono; $('bizName').textContent = b.name; $('bizState').textContent = b.sub;
  $('onixEcom').classList.toggle('hidden', tenant !== 'turismo_onix_patagonia');
  $('chat').innerHTML = ''; addMsg('b', b.welcome);
  $('prompts').innerHTML = b.chips.map(c => `<button class="prompt-chip" type="button">${c}</button>`).join('');
  $('prompts').querySelectorAll('.prompt-chip').forEach(btn => btn.onclick = () => sendMessage(btn.textContent));
}
async function loadLeads(){
  const k = getKey(); if(!k) return;
  const r = await fetch('/leads?limit=30', {headers:{'X-API-KEY':k}});
  if(!r.ok) return;
  const data = await r.json();
  cachedLeads = data.leads || [];
  $('mLeads').textContent = String(cachedLeads.length);
  if(!cachedLeads.length){ $('leads').innerHTML='<div style="font-size:12px;color:var(--muted)">Sin registros todavía.</div>'; return; }
  $('leads').innerHTML = cachedLeads.slice(0,10).map(l => {
    const cls = l.bot_pausado ? 'hum' : (l.intencion==='reserva_caliente' ? 'hot' : '');
    const lbl = l.bot_pausado ? 'Derivado' : (l.intencion==='reserva_caliente' ? 'Reserva caliente' : 'Consulta');
    return `<div class="lead"><div class="lead-top"><span class="pill ${cls}">${lbl}</span><span style="font-size:11px;color:var(--muted)">${l.user_id}</span></div><div style="font-size:12.5px">"${l.ultimo_mensaje}"</div></div>`;
  }).join('');
}
async function sendMessage(text){
  const k = getKey();
  if(!k){ $('keyModal').classList.add('open'); return false; }
  const m = (text || $('msg').value).trim();
  if(!m) return false;
  if(!text) $('msg').value = '';
  addMsg('u', m);
  $('bizState').textContent = 'Escribiendo respuesta...';
  const r = await fetch('/chat', {
    method:'POST', headers:{'Content-Type':'application/json','X-API-KEY':k},
    body:JSON.stringify({tenant_id:tenant,user_id:userId,message:m,canal:'web_onix'})
  });
  $('bizState').textContent = BIZ[tenant].sub;
  const d = await r.json();
  if(!r.ok){ addMsg('b', r.status===401 ? 'Actualiza tu clave en "Activar sesión".' : 'Error temporal.'); return false; }
  if(d.latency_ms) $('mLatency').textContent = (d.latency_ms/1000).toFixed(1) + ' s';
  paused = Boolean(d.bot_pausado); syncPauseUI();
  addMsg('b', d.reply); loadLeads(); return true;
}

$('qTour').onchange = updateQuote; $('qTrans').onchange = updateQuote; $('qPax').oninput = updateQuote;
$('sendQuoteBtn').onclick = () => {
  const tour = $('qTour').value==='frente' ? 'Frente del Glaciar' : 'Laguna Andina';
  const trans = $('qTrans').value==='con' ? 'con transporte desde Cochrane' : 'sin transporte';
  const pax = $('qPax').value || '2', dt = $('qDate').value || 'por definir';
  sendMessage(`Hola! Cotizé en la web: ${tour} (${trans}) para ${pax} pasajeros el ${dt}. Total estimado ${$('qTotal').textContent}. ¿Tienen disponibilidad?`);
};
$('csvBtn').onclick = () => {
  if(!cachedLeads.length) return;
  const rows = [['fecha','empresa','pasajero','intencion','derivado','mensaje']].concat(
    cachedLeads.map(l => [l.created_at, l.tenant_id, l.user_id, l.intencion, l.bot_pausado, (l.ultimo_mensaje||'').replace(/"/g,'""')])
  );
  const csv = rows.map(r => r.map(x => `"${x}"`).join(',')).join('\\n');
  const a = document.createElement('a');
  a.href = 'data:text/csv;charset=utf-8,' + encodeURIComponent(csv);
  a.download = 'seguimiento_australis_leads.csv'; a.click();
};
$('autoBtn').onclick = async () => {
  if(!getKey()){ $('keyModal').classList.add('open'); return; }
  $('autoBtn').disabled = true; $('autoBtn').querySelector('span').textContent = 'Ejecutando prueba...';
  userId = 'pasajero_' + Math.floor(1000 + Math.random()*9000);
  paused = false; syncPauseUI(); $('chat').innerHTML = '';
  for(const q of BIZ[tenant].script){
    const ok = await sendMessage(q); if(!ok) break;
    await new Promise(res => setTimeout(res, 950));
  }
  $('autoBtn').disabled = false; $('autoBtn').querySelector('span').textContent = 'Repetir demostración guiada';
};
document.querySelectorAll('.tab[data-tenant]').forEach(btn => {
  btn.onclick = () => {
    document.querySelectorAll('.tab').forEach(x => x.classList.remove('active'));
    btn.classList.add('active'); tenant = btn.dataset.tenant;
    userId = 'pasajero_' + Math.floor(1000 + Math.random()*9000);
    paused = false; syncPauseUI();
    $('setupView').classList.add('hidden'); $('demoView').classList.remove('hidden'); $('autoBtn').classList.remove('hidden');
    renderTenant();
  };
});
$('setupTab').onclick = () => {
  document.querySelectorAll('.tab').forEach(x => x.classList.remove('active'));
  $('setupTab').classList.add('active'); $('demoView').classList.add('hidden'); $('autoBtn').classList.add('hidden'); $('setupView').classList.remove('hidden');
};
$('backDemoBtn').onclick = () => document.querySelector('.tab[data-tenant="'+tenant+'"]').click();
$('genProfileBtn').onclick = () => {
  $('profileOut').textContent = `FICHA AUSTRALIS\\nRubro: ${$('sType').value}\\nNegocio: ${$('sName').value||'Por definir'}\\nTarifas: ${$('sPrices').value||'Por definir'}\\nPolíticas: ${$('sRules').value||'Por definir'}`;
  $('profileOut').classList.remove('hidden');
};
$('pauseBtn').onclick = async () => {
  const k = getKey(); if(!k){ $('keyModal').classList.add('open'); return; }
  paused = !paused;
  await fetch(`/conversations/${tenant}/${encodeURIComponent(userId)}/pause`,{method:'POST',headers:{'Content-Type':'application/json','X-API-KEY':k},body:JSON.stringify({paused})});
  syncPauseUI();
};
$('keyBtn').onclick = () => { $('keyInput').value = getKey(); $('keyModal').classList.add('open'); };
$('closeModalBtn').onclick = () => $('keyModal').classList.remove('open');
$('saveKeyBtn').onclick = () => { setKey($('keyInput').value.trim()); $('keyModal').classList.remove('open'); loadLeads(); };
$('sendBtn').onclick = () => sendMessage();
$('msg').addEventListener('keydown', e => { if(e.key==='Enter') sendMessage(); });

syncKeyUI(); syncPauseUI(); updateQuote(); renderTenant(); loadLeads();
</script>
</body>
</html>"""
