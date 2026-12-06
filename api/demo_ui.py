from __future__ import annotations

DEMO_HTML = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Australis · Atención Comercial para Turismo en Aysén</title>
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
  .wrap{max-width:1120px;margin:0 auto;padding:24px 18px 56px}

  /* Header */
  .nav{display:flex;align-items:center;justify-content:space-between;gap:12px;padding-bottom:20px;border-bottom:1px solid var(--line);margin-bottom:32px}
  .brand{display:flex;align-items:baseline;gap:10px}
  .brand-word{font-family:'Instrument Serif',Georgia,serif;font-size:26px;letter-spacing:-.01em;color:var(--ink)}
  .brand-loc{font-size:12px;color:var(--muted);font-weight:500}
  .nav-actions{display:flex;align-items:center;gap:10px}
  .btn-text{background:none;border:1px solid var(--line-strong);color:var(--ink);padding:8px 14px;border-radius:10px;font-size:12.5px;font-weight:600;cursor:pointer;display:inline-flex;align-items:center;gap:7px;transition:.15s}
  .btn-text:hover{background:var(--subtle)}
  .dot{width:7px;height:7px;border-radius:50%;background:var(--forest)}
  .dot.off{background:#B45309}

  /* Editorial Hero */
  .hero{display:grid;grid-template-columns:1fr;gap:24px;margin-bottom:30px;align-items:end}
  @media(min-width:860px){.hero{grid-template-columns:1.35fr .65fr}}
  .eyebrow{font-size:11.5px;font-weight:600;text-transform:uppercase;letter-spacing:.09em;color:var(--forest);margin-bottom:10px}
  .hero h1{margin:0;font-family:'Instrument Serif',Georgia,serif;font-size:clamp(34px,5vw,52px);line-height:1.08;font-weight:400;letter-spacing:-.02em;color:var(--ink)}
  .hero p{margin:14px 0 0;font-size:15px;color:var(--muted);max-width:600px}
  .hero-stats{display:grid;grid-template-columns:1fr 1fr;gap:12px;border-top:1px solid var(--line);padding-top:16px}
  .stat-num{font-family:'Instrument Serif',Georgia,serif;font-size:32px;line-height:1;color:var(--ink)}
  .stat-cap{font-size:11.5px;color:var(--muted);margin-top:5px}

  /* Control Bar */
  .toolbar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;margin-bottom:18px}
  .tabs{display:inline-flex;gap:4px;background:var(--subtle);padding:4px;border-radius:12px;border:1px solid var(--line);flex-wrap:wrap}
  .tab{border:none;background:transparent;color:var(--muted);padding:8px 14px;border-radius:9px;font-size:13px;font-weight:600;cursor:pointer;transition:.15s}
  .tab.active{background:var(--card);color:var(--ink);box-shadow:0 1px 3px rgba(0,0,0,.06)}
  .btn-primary{background:var(--forest);color:#FAF8F4;border:none;padding:10px 16px;border-radius:10px;font-size:13px;font-weight:600;cursor:pointer;display:inline-flex;align-items:center;gap:8px;transition:.15s}
  .btn-primary:hover{background:var(--forest-hover)}
  .btn-primary:disabled{opacity:.6;cursor:wait}

  /* Main Workspace */
  .grid{display:grid;grid-template-columns:1fr;gap:20px;align-items:start}
  @media(min-width:880px){.grid{grid-template-columns:1.2fr .8fr}}

  /* Clean Messaging Preview */
  .chat-card{background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden}
  .chat-head{padding:14px 18px;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;background:var(--card)}
  .biz-row{display:flex;align-items:center;gap:11px}
  .biz-monogram{width:36px;height:36px;border-radius:10px;background:var(--forest-soft);color:var(--forest);display:flex;align-items:center;justify-content:center;font-family:'Instrument Serif',serif;font-size:19px}
  .biz-name{font-size:14px;font-weight:600;color:var(--ink)}
  .biz-status{font-size:11.5px;color:var(--forest);margin-top:1px}
  .lang-badge{font-size:11px;font-weight:600;color:var(--muted);border:1px solid var(--line);padding:4px 9px;border-radius:99px}

  .chat-body{height:385px;overflow-y:auto;padding:18px;background:#F7F5F0;display:flex;flex-direction:column;gap:11px}
  .msg{max-width:84%;padding:11px 14px;border-radius:14px;font-size:13.5px;line-height:1.5;white-space:pre-wrap;animation:fade .2s ease}
  @keyframes fade{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:translateY(0)}}
  .msg.u{align-self:flex-end;background:var(--forest);color:#FAF8F4;border-bottom-right-radius:4px}
  .msg.b{align-self:flex-start;background:var(--card);color:var(--ink);border:1px solid var(--line);border-bottom-left-radius:4px}
  .msg-meta{font-size:10px;margin-top:5px;opacity:.65;text-align:right}

  .prompts{padding:10px 14px;border-top:1px solid var(--line);background:var(--card);display:flex;gap:7px;overflow-x:auto}
  .prompt-chip{flex:0 0 auto;background:var(--paper);border:1px solid var(--line-strong);color:var(--ink);padding:6px 11px;border-radius:99px;font-size:12px;cursor:pointer;transition:.15s}
  .prompt-chip:hover{border-color:var(--forest);background:var(--forest-soft)}

  .chat-input{padding:12px 14px;border-top:1px solid var(--line);background:var(--card);display:flex;gap:8px;align-items:center}
  .chat-input input{flex:1;border:1px solid var(--line-strong);background:var(--paper);border-radius:10px;padding:10px 13px;font-size:13.5px;color:var(--ink);outline:none}
  .chat-input input:focus{border-color:var(--forest);background:var(--card)}

  /* Side Owner Panel */
  .side{display:flex;flex-direction:column;gap:16px}
  .card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px}
  .card h3{margin:0 0 4px;font-size:14.5px;font-weight:600;color:var(--ink)}
  .card-desc{margin:0 0 14px;font-size:12.5px;color:var(--muted)}
  .metrics-row{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:14px}
  .metric-box{background:var(--paper);border:1px solid var(--line);border-radius:12px;padding:11px 12px}
  .metric-k{font-size:11px;color:var(--muted);font-weight:500}
  .metric-v{font-family:'Instrument Serif',serif;font-size:24px;color:var(--ink);line-height:1.1;margin-top:3px}
  .control-box{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:12px;border-radius:12px;background:var(--subtle);border:1px solid var(--line)}
  .btn-outline{background:var(--card);border:1px solid var(--line-strong);color:var(--ink);padding:7px 12px;border-radius:9px;font-size:12px;font-weight:600;cursor:pointer}
  .btn-outline.paused{background:var(--amber-soft);border-color:#F59E0B;color:var(--amber)}

  .leads{display:flex;flex-direction:column;gap:9px;max-height:270px;overflow-y:auto}
  .lead{padding:11px 12px;border-radius:12px;background:var(--paper);border:1px solid var(--line)}
  .lead-top{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:4px}
  .pill{font-size:10.5px;font-weight:600;padding:2px 8px;border-radius:99px;background:var(--subtle);color:var(--muted)}
  .pill.hot{background:var(--forest-soft);color:var(--forest)}
  .pill.hum{background:var(--amber-soft);color:var(--amber)}
  .lead-txt{font-size:12.5px;color:var(--ink)}

  /* Setup Form */
  .form-grid{display:grid;gap:14px;max-width:680px}
  .field label{display:block;font-size:12px;font-weight:600;color:var(--ink);margin-bottom:5px}
  .field input,.field select,.field textarea{width:100%;background:var(--paper);border:1px solid var(--line-strong);border-radius:10px;padding:10px 12px;font-size:13.5px;color:var(--ink);font-family:inherit}
  .field input:focus,.field select:focus,.field textarea:focus{outline:none;border-color:var(--forest);background:var(--card)}

  /* Footer */
  .foot{margin-top:34px;padding-top:18px;border-top:1px solid var(--line);display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px;font-size:12px;color:var(--muted)}

  /* Modal */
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
    <div class="nav-actions">
      <button id="keyBtn" class="btn-text" type="button">
        <span id="keyDot" class="dot off"></span>
        <span id="keyTxt">Activar sesión</span>
      </button>
    </div>
  </header>

  <section class="hero">
    <div>
      <div class="eyebrow">Atención comercial por WhatsApp para turismo</div>
      <h1>Responde cada consulta en segundos, sin perder el trato humano.</h1>
      <p>Diseñado desde Aysén para alojamientos, navegaciones, transfers y operadores de la Carretera Austral. Atiende en español, inglés y portugués con tus tarifas oficiales y deriva al dueño ante cualquier caso especial.</p>
    </div>
    <div class="hero-stats">
      <div>
        <div class="stat-num">82%</div>
        <div class="stat-cap">Consultas repetitivas resueltas automáticamente (Canary AI, 2026)</div>
      </div>
      <div>
        <div class="stat-num">+54%</div>
        <div class="stat-cap">Aumento promedio en servicios adicionales y upsells</div>
      </div>
    </div>
  </section>

  <div class="toolbar">
    <div class="tabs">
      <button class="tab active" data-tenant="aysen_alojamiento_demo" type="button">Alojamiento &amp; Lodge</button>
      <button class="tab" data-tenant="aysen_tours_demo" type="button">Navegación &amp; Tours</button>
      <button id="setupTab" class="tab" type="button">Configurar negocio</button>
    </div>
    <button id="autoBtn" class="btn-primary" type="button">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><polygon points="5 3 19 12 5 21 5 3"/></svg>
      <span>Ejecutar demostración guiada</span>
    </button>
  </div>

  <main id="demoView" class="grid">
    <section class="chat-card">
      <div class="chat-head">
        <div class="biz-row">
          <div id="bizMono" class="biz-monogram">A</div>
          <div>
            <div id="bizName" class="biz-name">Cabañas &amp; Lodge Patagonia Aysén</div>
            <div id="bizState" class="biz-status">En línea · Respuesta inmediata</div>
          </div>
        </div>
        <span class="lang-badge">ES · EN · PT</span>
      </div>

      <div id="chat" class="chat-body"></div>
      <div id="prompts" class="prompts"></div>

      <div class="chat-input">
        <input id="msg" placeholder="Escribe una consulta como pasajero (español, inglés o portugués)...">
        <button id="sendBtn" class="btn-primary" type="button">Enviar</button>
      </div>
    </section>

    <aside class="side">
      <div class="card">
        <h3>Panel de control en vivo</h3>
        <p class="card-desc">Métricas reales de esta sesión y control directo para pausar el asistente en cualquier momento.</p>
        <div class="metrics-row">
          <div class="metric-box">
            <div class="metric-k">Última respuesta</div>
            <div id="mLatency" class="metric-v">—</div>
          </div>
          <div class="metric-box">
            <div class="metric-k">Consultas registradas</div>
            <div id="mLeads" class="metric-v">—</div>
          </div>
        </div>
        <div class="control-box">
          <div>
            <div id="modeTitle" style="font-size:13px;font-weight:600">Asistente activo</div>
            <div id="modeSub" style="font-size:11.5px;color:var(--muted)">Derivación automática en reclamos o descuentos</div>
          </div>
          <button id="pauseBtn" class="btn-outline" type="button">Pausar</button>
        </div>
      </div>

      <div class="card">
        <h3>Registro de interesados</h3>
        <p class="card-desc">Cada pasajero queda guardado con su intención para facilitar el cierre del abono.</p>
        <div id="leads" class="leads">
          <div style="font-size:12.5px;color:var(--muted)">Inicia una consulta o ejecuta la demostración guiada para ver el registro en vivo.</div>
        </div>
      </div>
    </aside>
  </main>

  <section id="setupView" class="card hidden">
    <h3>Ficha de incorporación de negocio</h3>
    <p class="card-desc">Completa la información oficial de tu servicio. No necesitas conocimientos técnicos; estos datos definen exactamente qué puede y qué no puede responder el asistente.</p>
    <div class="form-grid">
      <div class="field"><label>Rubro turístico en Aysén</label>
        <select id="sType">
          <option>Alojamiento (Cabañas, Lodge u Hotel)</option>
          <option>Excursiones y Navegación (Capillas de Mármol, Glaciares)</option>
          <option>Transfer Aeropuerto Balmaceda / Rent-a-Car 4x4</option>
          <option>Pesca con Mosca y Turismo Aventura</option>
        </select>
      </div>
      <div class="field"><label>Nombre comercial</label><input id="sName" placeholder="Ej: Lodge Río Baker"></div>
      <div class="field"><label>Tarifas oficiales vigentes</label><input id="sPrices" placeholder="Ej: Cabaña 2 personas $95.000 CLP/noche, tinaja $35.000 CLP"></div>
      <div class="field"><label>Políticas, horarios y condiciones climáticas</label><textarea id="sRules" rows="3" placeholder="Ej: Check-in 15:00, check-out 11:00, zarpes sujetos a autorización de la Armada"></textarea></div>
      <div style="display:flex;gap:10px;flex-wrap:wrap">
        <button id="genProfileBtn" class="btn-primary" type="button">Generar ficha lista</button>
        <button id="backDemoBtn" class="btn-text" type="button">Volver a la demostración</button>
      </div>
      <pre id="profileOut" class="hidden" style="background:var(--paper);border:1px solid var(--line-strong);border-radius:12px;padding:14px;font-size:12px;color:var(--forest);white-space:pre-wrap;margin:0"></pre>
    </div>
  </section>

  <footer class="foot">
    <span>Desarrollado en la Región de Aysén · Cumple políticas oficiales de WhatsApp Business (derivación humana obligatoria).</span>
    <span>Cero tarifas inventadas · Historial por pasajero</span>
  </footer>
</div>

<div id="keyModal" class="modal">
  <div class="modal-card">
    <h3 style="margin:0 0 6px;font-size:16px">Activar sesión de demostración</h3>
    <p class="card-desc">Ingresa tu clave de acceso una sola vez. Se guarda únicamente en este navegador.</p>
    <div class="field" style="margin-bottom:14px"><input id="keyInput" type="password" placeholder="Clave de acceso"></div>
    <div style="display:flex;justify-content:flex-end;gap:8px">
      <button id="closeModalBtn" class="btn-text" type="button">Cancelar</button>
      <button id="saveKeyBtn" class="btn-primary" type="button">Activar</button>
    </div>
  </div>
</div>

<script>
const $ = id => document.getElementById(id);
let tenant = 'aysen_alojamiento_demo';
let userId = 'pasajero_' + Math.floor(1000 + Math.random()*9000);
let paused = false;

const BIZ = {
  aysen_alojamiento_demo: {
    mono: 'C',
    name: 'Cabañas & Lodge Patagonia Aysén',
    welcome: 'Bienvenido a Cabañas & Lodge Patagonia Aysén. Puedes consultar tarifas de temporada, horarios, tinaja o transfer desde Aeropuerto Balmaceda.',
    chips: [
      '¿Cuál es la tarifa para 2 personas en enero?',
      'Hi, we arrive at Balmaceda airport. Do you arrange transfers?',
      '¿Aceptan mascotas y cuál es el horario de check-in?',
      'Necesito hablar con el dueño'
    ],
    script: [
      'Hola, cuál es la tarifa de cabaña para 2 personas en enero?',
      'Llegamos en vuelo a Balmaceda el 15 de enero por 3 noches. Podemos agregar tinaja caliente?',
      'Hi! Switching to English for my partner: what is the check-in time?',
      'Me puedes hacer un 40% de descuento y confirmar disponibilidad ahora?',
      'Perfecto, prefiero hablar con el dueño para coordinar el abono'
    ]
  },
  aysen_tours_demo: {
    mono: 'E',
    name: 'Expediciones & Navegación Aysén',
    welcome: 'Bienvenido a Expediciones Aysén. Te entrego información oficial sobre Capillas de Mármol, Glaciar Exploradores y salidas desde Coyhaique o Puerto Río Tranquilo.',
    chips: [
      'Tarifa Full Day Capillas de Mármol desde Coyhaique',
      'What happens if wind cancels the boat tour?',
      'Nivel físico para Glaciar Exploradores',
      'Quiero hablar con un coordinador'
    ],
    script: [
      'Hola, cuál es el valor del Full Day a Capillas de Mármol desde Coyhaique?',
      'Somos 4 personas para la segunda semana de enero, qué incluye el tour?',
      'What happens if strong wind cancels the sailing?',
      'También queremos hacer Glaciar Exploradores, es apto para principiantes?',
      'Quiero hablar con un humano para coordinar la reserva'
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
function addMsg(cls, txt){
  const d = document.createElement('div');
  d.className = 'msg ' + cls;
  const b = document.createElement('div'); b.textContent = txt;
  const m = document.createElement('div'); m.className = 'msg-meta'; m.textContent = hhmm();
  d.appendChild(b); d.appendChild(m);
  $('chat').appendChild(d);
  $('chat').scrollTop = $('chat').scrollHeight;
}
function syncPauseUI(){
  $('pauseBtn').textContent = paused ? 'Reanudar' : 'Pausar';
  $('pauseBtn').className = paused ? 'btn-outline paused' : 'btn-outline';
  $('modeTitle').textContent = paused ? 'Asistente pausado (modo humano)' : 'Asistente activo';
  $('modeSub').textContent = paused ? 'El encargado tomó el control de este chat' : 'Derivación automática en reclamos o descuentos';
}
function renderTenant(){
  const b = BIZ[tenant];
  $('bizMono').textContent = b.mono;
  $('bizName').textContent = b.name;
  $('chat').innerHTML = '';
  addMsg('b', b.welcome);
  $('prompts').innerHTML = b.chips.map(c => `<button class="prompt-chip" type="button">${c}</button>`).join('');
  $('prompts').querySelectorAll('.prompt-chip').forEach(btn => btn.onclick = () => sendMessage(btn.textContent));
}
async function loadLeads(){
  const k = getKey(); if(!k) return;
  const r = await fetch('/leads?limit=15', {headers:{'X-API-KEY':k}});
  if(!r.ok) return;
  const data = await r.json();
  $('mLeads').textContent = String(data.count || 0);
  if(!data.leads.length){ $('leads').innerHTML='<div style="font-size:12.5px;color:var(--muted)">Sin registros todavía.</div>'; return; }
  $('leads').innerHTML = data.leads.map(l => {
    const cls = l.bot_pausado ? 'hum' : (l.intencion==='reserva_caliente' ? 'hot' : '');
    const lbl = l.bot_pausado ? 'Derivado al dueño' : (l.intencion==='reserva_caliente' ? 'Reserva caliente' : 'Consulta');
    return `<div class="lead"><div class="lead-top"><span class="pill ${cls}">${lbl}</span><span style="font-size:11px;color:var(--muted)">${l.user_id}</span></div><div class="lead-txt">"${l.ultimo_mensaje}"</div></div>`;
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
    method:'POST',
    headers:{'Content-Type':'application/json','X-API-KEY':k},
    body:JSON.stringify({tenant_id:tenant,user_id:userId,message:m,canal:'demo'})
  });
  $('bizState').textContent = 'En línea · Respuesta inmediata';
  const d = await r.json();
  if(!r.ok){
    addMsg('b', r.status===401 ? 'La clave de sesión no es válida. Actualízala en "Activar sesión".' : 'Error temporal al consultar el servidor.');
    return false;
  }
  if(d.latency_ms) $('mLatency').textContent = (d.latency_ms/1000).toFixed(1) + ' s';
  paused = Boolean(d.bot_pausado);
  syncPauseUI();
  addMsg('b', d.reply);
  loadLeads();
  return true;
}

$('autoBtn').onclick = async () => {
  if(!getKey()){ $('keyModal').classList.add('open'); return; }
  $('autoBtn').disabled = true;
  $('autoBtn').querySelector('span').textContent = 'Ejecutando prueba en vivo...';
  userId = 'pasajero_' + Math.floor(1000 + Math.random()*9000);
  paused = false; syncPauseUI();
  $('chat').innerHTML = '';
  for(const q of BIZ[tenant].script){
    const ok = await sendMessage(q);
    if(!ok) break;
    await new Promise(res => setTimeout(res, 950));
  }
  $('autoBtn').disabled = false;
  $('autoBtn').querySelector('span').textContent = 'Repetir demostración guiada';
};

document.querySelectorAll('.tab[data-tenant]').forEach(btn => {
  btn.onclick = () => {
    document.querySelectorAll('.tab').forEach(x => x.classList.remove('active'));
    btn.classList.add('active');
    tenant = btn.dataset.tenant;
    userId = 'pasajero_' + Math.floor(1000 + Math.random()*9000);
    paused = false; syncPauseUI();
    $('setupView').classList.add('hidden');
    $('demoView').classList.remove('hidden');
    $('autoBtn').classList.remove('hidden');
    renderTenant();
  };
});
$('setupTab').onclick = () => {
  document.querySelectorAll('.tab').forEach(x => x.classList.remove('active'));
  $('setupTab').classList.add('active');
  $('demoView').classList.add('hidden');
  $('autoBtn').classList.add('hidden');
  $('setupView').classList.remove('hidden');
};
$('backDemoBtn').onclick = () => document.querySelector('.tab[data-tenant="'+tenant+'"]').click();
$('genProfileBtn').onclick = () => {
  const txt = `FICHA OFICIAL AUSTRALIS\\nRubro: ${$('sType').value}\\nNegocio: ${$('sName').value||'Por definir'}\\nTarifas: ${$('sPrices').value||'Por definir'}\\nPolíticas: ${$('sRules').value||'Por definir'}`;
  $('profileOut').textContent = txt;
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

syncKeyUI(); syncPauseUI(); renderTenant(); loadLeads();
</script>
</body>
</html>"""
