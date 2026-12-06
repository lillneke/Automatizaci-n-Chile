from __future__ import annotations

import html as _html
from typing import Any

BASE_CSS = """
  :root{
    --paper:#FAF8F4; --card:#FFFFFF; --subtle:#F3EFE8;
    --ink:#1C1A17; --muted:#635E56; --line:rgba(28,26,23,.10); --line-strong:rgba(28,26,23,.18);
    --forest:#1B4332; --forest-hover:#143326; --forest-soft:#EBF3EE;
    --amber:#9A3412; --amber-soft:#FEF3C7;
  }
  *{box-sizing:border-box}
  body{margin:0;background:var(--paper);color:var(--ink);font-family:'Inter',-apple-system,BlinkMacSystemFont,sans-serif;line-height:1.55;-webkit-font-smoothing:antialiased}
  .serif{font-family:'Instrument Serif',Georgia,serif}
  .btn{background:var(--forest);color:#FAF8F4;border:none;padding:10px 16px;border-radius:10px;font-size:13px;font-weight:600;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:8px;text-decoration:none}
  .btn:hover{background:var(--forest-hover)}
  .btn-out{background:var(--card);border:1px solid var(--line-strong);color:var(--ink);padding:9px 14px;border-radius:10px;font-size:13px;font-weight:600;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center;gap:6px}
  .btn-out:hover{background:var(--subtle)}
  .card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:20px}
  .field{margin-bottom:12px}
  .field label{display:block;font-size:12px;font-weight:600;color:var(--ink);margin-bottom:5px}
  .field input,.field select,.field textarea{width:100%;background:var(--paper);border:1px solid var(--line-strong);border-radius:10px;padding:10px 12px;font-size:13.5px;color:var(--ink);font-family:inherit}
  .field input:focus,.field select:focus,.field textarea:focus{outline:none;border-color:var(--forest);background:var(--card)}
  .hidden{display:none}
"""

FONTS = """<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">"""

LANDING_HTML = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Kriolum · Plataforma SaaS para Turismo en Chile</title>{FONTS}
<style>{BASE_CSS}
  .wrap{{max-width:1040px;margin:0 auto;padding:24px 18px 56px}}
  .nav{{display:flex;justify-content:space-between;align-items:center;padding-bottom:18px;border-bottom:1px solid var(--line);margin-bottom:36px}}
  .grid{{display:grid;grid-template-columns:1fr;gap:28px;align-items:start}}
  @media(min-width:860px){{.grid{{grid-template-columns:1.15fr .85fr}}}}
  .eyebrow{{font-size:11.5px;font-weight:600;text-transform:uppercase;letter-spacing:.09em;color:var(--forest);margin-bottom:10px}}
  h1{{margin:0;font-family:'Instrument Serif',serif;font-size:clamp(36px,5vw,52px);line-height:1.08;font-weight:400}}
  .lead{{font-size:15px;color:var(--muted);margin:14px 0 22px;max-width:540px}}
  .list{{display:grid;gap:10px;margin-bottom:24px}}
  .li{{padding:12px 14px;border-radius:12px;background:var(--card);border:1px solid var(--line);font-size:13px}}
  .li b{{display:block;margin-bottom:2px}}
  .tabs{{display:grid;grid-template-columns:1fr 1fr;gap:4px;background:var(--subtle);padding:4px;border-radius:11px;margin-bottom:16px}}
  .tab{{border:none;background:transparent;padding:9px;border-radius:8px;font-size:13px;font-weight:600;color:var(--muted);cursor:pointer}}
  .tab.active{{background:var(--card);color:var(--ink);box-shadow:0 1px 3px rgba(0,0,0,.06)}}
  .err{{color:#991B1B;background:#FEE2E2;padding:9px 12px;border-radius:9px;font-size:12.5px;margin-bottom:12px}}
</style></head>
<body><div class="wrap">
  <header class="nav">
    <div><span class="serif" style="font-size:27px">Kriolum</span> <span style="font-size:12px;color:var(--muted);margin-left:8px">Aysén · Chile</span></div>
    <a class="btn-out" href="/t/turismo_onix_patagonia">Ver vitrina ejemplo (Turismo Onix)</a>
  </header>
  <main class="grid">
    <section>
      <div class="eyebrow">Software de gestión y atención comercial para turismo</div>
      <h1>Tu negocio turístico ordenado, protegido y respondiendo 24/7.</h1>
      <p class="lead">Cada operador tiene su cuenta privada con correo y contraseña, su propia vitrina de cotización, control de Fichas Decreto N°222 y registro financiero listo para el contador y el SII.</p>
      <div class="list">
        <div class="li"><b>Aislamiento total por empresa</b>Cada alojamiento, agencia o transfer accede únicamente a sus pasajeros, tarifas y reportes.</div>
        <div class="li"><b>Respaldo legal y operativo chileno</b>Seguimiento por salida de Ficha de Aceptación de Riesgo (Decreto N°222) y boletas/facturas SII.</div>
        <div class="li"><b>Atención trilingüe con derivación humana</b>Responde en español, inglés y portugués sin inventar precios y se pausa ante reclamos o descuentos.</div>
      </div>
    </section>
    <section class="card">
      <div class="tabs">
        <button id="tReg" class="tab active" type="button">Crear cuenta (14 días gratis)</button>
        <button id="tLog" class="tab" type="button">Iniciar sesión</button>
      </div>
      <div id="errBox" class="err hidden"></div>
      <form id="regForm">
        <div class="field"><label>Tu nombre</label><input id="rName" required placeholder="Ej: Richard Almonacid"></div>
        <div class="field"><label>Nombre de tu empresa turística</label><input id="rBiz" required placeholder="Ej: Turismo Onix Patagonia"></div>
        <div class="field"><label>Rubro</label>
          <select id="rVert"><option>Excursiones y Navegación</option><option>Alojamiento (Cabañas / Lodge / Hotel)</option><option>Transfer / Rent-a-Car 4x4</option><option>Pesca con Mosca / Aventura</option></select>
        </div>
        <div class="field"><label>Ciudad / Región</label><input id="rCity" value="Coyhaique, Región de Aysén" required></div>
        <div class="field"><label>Correo electrónico</label><input id="rEmail" type="email" required placeholder="contacto@tuempresa.cl"></div>
        <div class="field"><label>Contraseña (mínimo 6 caracteres)</label><input id="rPass" type="password" required minlength="6"></div>
        <button class="btn" style="width:100%" type="submit">Crear mi espacio privado</button>
      </form>
      <form id="logForm" class="hidden">
        <div class="field"><label>Correo electrónico</label><input id="lEmail" type="email" required placeholder="contacto@tuempresa.cl"></div>
        <div class="field"><label>Contraseña</label><input id="lPass" type="password" required></div>
        <button class="btn" style="width:100%" type="submit">Entrar a mi panel</button>
      </form>
    </section>
  </main>
</div>
<script>
const $ = id => document.getElementById(id);
if(localStorage.getItem('kriolum_token')) location.href='/app';
function showErr(m){{ $('errBox').textContent=m; $('errBox').classList.remove('hidden'); }}
$('tReg').onclick = () => {{ $('tReg').classList.add('active'); $('tLog').classList.remove('active'); $('regForm').classList.remove('hidden'); $('logForm').classList.add('hidden'); $('errBox').classList.add('hidden'); }};
$('tLog').onclick = () => {{ $('tLog').classList.add('active'); $('tReg').classList.remove('active'); $('logForm').classList.remove('hidden'); $('regForm').classList.add('hidden'); $('errBox').classList.add('hidden'); }};
$('regForm').onsubmit = async e => {{
  e.preventDefault(); $('errBox').classList.add('hidden');
  const r = await fetch('/auth/register',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{full_name:$('rName').value,business_name:$('rBiz').value,vertical:$('rVert').value,city:$('rCity').value,email:$('rEmail').value,password:$('rPass').value}})}});
  const d = await r.json();
  if(!r.ok){{ showErr(d.detail||'No se pudo crear la cuenta'); return; }}
  localStorage.setItem('kriolum_token', d.token); location.href='/app';
}};
$('logForm').onsubmit = async e => {{
  e.preventDefault(); $('errBox').classList.add('hidden');
  const r = await fetch('/auth/login',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{email:$('lEmail').value,password:$('lPass').value}})}});
  const d = await r.json();
  if(!r.ok){{ showErr(d.detail||'Credenciales inválidas'); return; }}
  localStorage.setItem('kriolum_token', d.token); location.href='/app';
}};
</script></body></html>"""

APP_HTML = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Panel Privado · Kriolum</title>{FONTS}
<style>{BASE_CSS}
  .wrap{{max-width:1120px;margin:0 auto;padding:20px 16px 56px}}
  .nav{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;padding-bottom:16px;border-bottom:1px solid var(--line);margin-bottom:20px}}
  .tabs{{display:inline-flex;gap:4px;background:var(--subtle);padding:4px;border-radius:12px;border:1px solid var(--line);flex-wrap:wrap;margin-bottom:18px}}
  .tab{{border:none;background:transparent;padding:8px 14px;border-radius:9px;font-size:13px;font-weight:600;color:var(--muted);cursor:pointer}}
  .tab.active{{background:var(--card);color:var(--ink);box-shadow:0 1px 3px rgba(0,0,0,.06)}}
  .kpis{{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;margin-bottom:18px}}
  @media(min-width:760px){{.kpis{{grid-template-columns:repeat(4,1fr)}}}}
  .kpi{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px}}
  .kpi-k{{font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:.04em}}
  .kpi-v{{font-family:'Instrument Serif',serif;font-size:28px;line-height:1.1;margin-top:4px}}
  table{{width:100%;border-collapse:collapse;font-size:13px}}
  th,td{{text-align:left;padding:10px 8px;border-bottom:1px solid var(--line)}}
  th{{font-size:11.5px;color:var(--muted);font-weight:600;text-transform:uppercase}}
  .pill{{display:inline-block;padding:2px 8px;border-radius:99px;font-size:11px;font-weight:600;background:var(--subtle);color:var(--muted)}}
  .pill.ok{{background:var(--forest-soft);color:var(--forest)}}
  .pill.warn{{background:var(--amber-soft);color:var(--amber)}}
  .chat-box{{height:320px;overflow-y:auto;background:#F7F5F0;border:1px solid var(--line);border-radius:12px;padding:14px;display:flex;flex-direction:column;gap:9px;margin-bottom:10px}}
  .msg{{max-width:82%;padding:9px 13px;border-radius:12px;font-size:13.5px;white-space:pre-wrap}}
  .msg.u{{align-self:flex-end;background:var(--forest);color:#FAF8F4}}
  .msg.b{{align-self:flex-start;background:var(--card);border:1px solid var(--line)}}
</style></head>
<body><div class="wrap">
  <header class="nav">
    <div>
      <span class="serif" style="font-size:25px">Kriolum</span>
      <span id="bizLabel" style="font-size:13px;color:var(--forest);font-weight:600;margin-left:10px">Cargando...</span>
    </div>
    <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
      <a id="publicLink" class="btn-out" target="_blank" href="#">Abrir mi vitrina pública</a>
      <button id="logoutBtn" class="btn-out" type="button">Cerrar sesión</button>
    </div>
  </header>

  <section class="kpis">
    <div class="kpi"><div class="kpi-k">Ingresos CLP registrados</div><div id="kClp" class="kpi-v">$0</div></div>
    <div class="kpi"><div class="kpi-k">IVA 19% estimado</div><div id="kIva" class="kpi-v">$0</div></div>
    <div class="kpi"><div class="kpi-k">Boletas SII pendientes</div><div id="kSii" class="kpi-v">0</div></div>
    <div class="kpi"><div class="kpi-k">Fichas Decreto 222 pend.</div><div id="k222" class="kpi-v">0</div></div>
  </section>

  <div class="tabs">
    <button class="tab active" data-v="vWork" type="button">Flujo de reservas (Workflow)</button>
    <button class="tab" data-v="vChat" type="button">Mi Asistente IA &amp; Leads</button>
    <button class="tab" data-v="vConf" type="button">Mi Empresa (Tarifas y Reglas)</button>
  </div>

  <!-- TAB 1: WORKFLOW + FINANZAS SII -->
  <section id="vWork" class="card">
    <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-bottom:14px">
      <div><h3 style="margin:0;font-size:16px">Control operativo, Decreto N°222 y Boletas SII</h3>
      <div style="font-size:12px;color:var(--muted)">Cada empresa ve únicamente sus propias salidas y cuentas.</div></div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <button id="expCsvBtn" class="btn-out" type="button">Exportar CSV contador (SII)</button>
        <button id="toggleNewB" class="btn" type="button">+ Nueva reserva</button>
      </div>
    </div>

    <form id="newBForm" class="hidden" style="background:var(--paper);border:1px solid var(--line);border-radius:12px;padding:14px;margin-bottom:16px;display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px">
      <div class="field" style="margin:0"><label>Pasajero</label><input id="bGuest" required placeholder="Nombre completo"></div>
      <div class="field" style="margin:0"><label>WhatsApp / Correo</label><input id="bContact" placeholder="+56 9 ..."></div>
      <div class="field" style="margin:0"><label>Servicio / Excursión</label><input id="bServ" required placeholder="Ej: Laguna Andina"></div>
      <div class="field" style="margin:0"><label>Fecha</label><input id="bDate" type="date" required value="2027-01-15"></div>
      <div class="field" style="margin:0"><label>Pasajeros</label><input id="bPax" type="number" min="1" value="2"></div>
      <div class="field" style="margin:0"><label>Total (CLP)</label><input id="bAmt" type="number" min="0" value="220000"></div>
      <div class="field" style="margin:0"><label>Moneda pago</label><select id="bCur"><option value="CLP">CLP (Boleta c/IVA)</option><option value="USD">USD (Extranjero)</option></select></div>
      <div style="display:flex;align-items:end"><button class="btn" style="width:100%" type="submit">Guardar reserva</button></div>
    </form>

    <div style="overflow-x:auto">
      <table>
        <thead><tr><th>Fecha</th><th>Pasajero</th><th>Servicio</th><th>Total</th><th>Estado</th><th>Ficha 222</th><th>Boleta SII</th></tr></thead>
        <tbody id="bTable"><tr><td colspan="7" style="color:var(--muted)">Sin reservas aún. Haz clic en "+ Nueva reserva".</td></tr></tbody>
      </table>
    </div>
  </section>

  <!-- TAB 2: CHAT + LEADS -->
  <section id="vChat" class="card hidden">
    <h3 style="margin:0 0 6px;font-size:16px">Prueba tu asistente con tus datos actuales</h3>
    <div style="font-size:12.5px;color:var(--muted);margin-bottom:12px">Responde únicamente con las tarifas y políticas guardadas en "Mi Empresa".</div>
    <div id="chatBox" class="chat-box"><div class="msg b">Hola, escribe una consulta para probar cómo atiende tu asistente privado.</div></div>
    <div style="display:flex;gap:8px;margin-bottom:16px">
      <input id="cMsg" style="flex:1;border:1px solid var(--line-strong);border-radius:10px;padding:10px 12px" placeholder="Ej: Hola, cuánto sale para 2 personas en enero?">
      <button id="cSend" class="btn" type="button">Probar</button>
    </div>
    <h4 style="margin:0 0 8px;font-size:14px">Últimas consultas recibidas</h4>
    <div id="leadList" style="display:grid;gap:8px;font-size:13px;color:var(--muted)">Sin consultas todavía.</div>
  </section>

  <!-- TAB 3: CONFIG EMPRESA -->
  <section id="vConf" class="card hidden">
    <h3 style="margin:0 0 6px;font-size:16px">Configuración oficial de tu empresa</h3>
    <div style="font-size:12.5px;color:var(--muted);margin-bottom:14px">Cualquier cambio aquí actualiza al instante tu asistente IA y tu vitrina pública.</div>
    <form id="confForm" style="max-width:680px">
      <div class="field"><label>Nombre comercial</label><input id="cfName" required></div>
      <div class="field"><label>Rubro</label><input id="cfVert" required></div>
      <div class="field"><label>Ciudad / Región</label><input id="cfCity" required></div>
      <div class="field"><label>WhatsApp oficial</label><input id="cfWa"></div>
      <div class="field"><label>Tarifas oficiales (el bot solo usa esto)</label><textarea id="cfTar" rows="4"></textarea></div>
      <div class="field"><label>Políticas, clima y seguridad (Decreto N°222)</label><textarea id="cfPol" rows="4"></textarea></div>
      <button class="btn" type="submit">Guardar cambios</button>
      <span id="cfMsg" style="font-size:12.5px;color:var(--forest);margin-left:10px"></span>
    </form>
  </section>
</div>
<script>
const $ = id => document.getElementById(id);
const token = localStorage.getItem('kriolum_token');
if(!token) location.href='/login';
const authH = () => ({{'Content-Type':'application/json','Authorization':'Bearer '+token}});

async function loadAll(){{
  const r = await fetch('/app/workspace', {{headers:authH()}});
  if(r.status===401){{ localStorage.removeItem('kriolum_token'); location.href='/login'; return; }}
  const d = await r.json();
  $('bizLabel').textContent = d.tenant.business_name + ' · ' + d.tenant.city;
  $('publicLink').href = '/t/' + d.tenant.tenant_id;
  $('kClp').textContent = '$' + (d.finance.total_clp||0).toLocaleString('es-CL');
  $('kIva').textContent = '$' + (d.finance.iva_estimado_clp||0).toLocaleString('es-CL');
  $('kSii').textContent = String(d.finance.pending_boleta_sii||0);
  $('k222').textContent = String(d.finance.pending_ficha_222||0);
  $('cfName').value = d.tenant.business_name; $('cfVert').value = d.tenant.vertical;
  $('cfCity').value = d.tenant.city; $('cfWa').value = d.tenant.whatsapp;
  $('cfTar').value = d.tenant.tarifas; $('cfPol').value = d.tenant.politicas;

  if(!d.bookings.length){{ $('bTable').innerHTML='<tr><td colspan="7" style="color:var(--muted)">Sin reservas registradas. Crea la primera arriba.</td></tr>'; }}
  else {{
    $('bTable').innerHTML = d.bookings.map(b => `<tr>
      <td>${{b.travel_date}}</td><td><b>${{b.guest_name}}</b><br><span style="font-size:11px;color:var(--muted)">${{b.guest_contact}}</span></td>
      <td>${{b.service_name}} (${{b.pax}} pax)</td><td>$${{b.amount_clp.toLocaleString('es-CL')}} <span class="pill">${{b.currency}}</span></td>
      <td><select onchange="patchB(${{b.id}},{{status:this.value}})" style="padding:5px;border-radius:7px;border:1px solid var(--line-strong)">
        <option value="por_confirmar" ${{b.status==='por_confirmar'?'selected':''}}>Por confirmar</option>
        <option value="confirmada" ${{b.status==='confirmada'?'selected':''}}>Confirmada</option>
        <option value="completada" ${{b.status==='completada'?'selected':''}}>Completada</option>
      </select></td>
      <td><button class="btn-out" style="padding:5px 9px;font-size:11.5px" onclick="patchB(${{b.id}},{{ficha_222_ok:${{!b.ficha_222_ok}}}})">${{b.ficha_222_ok?'Firmada':'Pendiente'}}</button> <a class="btn-out" style="padding:5px 8px;font-size:11px" target="_blank" href="${{b.waiver_url}}">Link</a></td>
      <td><button class="btn-out" style="padding:5px 9px;font-size:11.5px" onclick="patchB(${{b.id}},{{boleta_sii_ok:${{!b.boleta_sii_ok}}}})">${{b.boleta_sii_ok?'Emitida':'Pendiente'}}</button></td>
    </tr>`).join('');
  }}
  $('leadList').innerHTML = d.leads.length ? d.leads.slice(0,12).map(l => `<div style="padding:10px;border:1px solid var(--line);border-radius:10px;background:var(--paper)"><b>${{l.user_id}}</b> <span class="pill ${{l.bot_pausado?'warn':'ok'}}">${{l.bot_pausado?'Derivado':l.intencion}}</span><div style="margin-top:4px;color:var(--ink)">"${{l.ultimo_mensaje}}"</div></div>`).join('') : 'Sin consultas todavía.';
}}

window.patchB = async (id, body) => {{
  await fetch('/app/bookings/'+id, {{method:'PATCH',headers:authH(),body:JSON.stringify(body)}});
  loadAll();
}};

document.querySelectorAll('.tab').forEach(t => t.onclick = () => {{
  document.querySelectorAll('.tab').forEach(x => x.classList.remove('active'));
  t.classList.add('active');
  ['vWork','vChat','vConf'].forEach(v => $(v).classList.toggle('hidden', v!==t.dataset.v));
}});
$('toggleNewB').onclick = () => $('newBForm').classList.toggle('hidden');
$('newBForm').onsubmit = async e => {{
  e.preventDefault();
  await fetch('/app/bookings',{{method:'POST',headers:authH(),body:JSON.stringify({{guest_name:$('bGuest').value,guest_contact:$('bContact').value,service_name:$('bServ').value,travel_date:$('bDate').value,pax:parseInt($('bPax').value||'2',10),amount_clp:parseInt($('bAmt').value||'0',10),currency:$('bCur').value}})}});
  $('newBForm').reset(); $('newBForm').classList.add('hidden'); loadAll();
}};
$('confForm').onsubmit = async e => {{
  e.preventDefault();
  const r = await fetch('/app/config',{{method:'POST',headers:authH(),body:JSON.stringify({{business_name:$('cfName').value,vertical:$('cfVert').value,city:$('cfCity').value,whatsapp:$('cfWa').value,tarifas:$('cfTar').value,politicas:$('cfPol').value}})}});
  $('cfMsg').textContent = r.ok ? 'Guardado y bot actualizado.' : 'Error al guardar.';
  loadAll();
}};
$('cSend').onclick = async () => {{
  const m = $('cMsg').value.trim(); if(!m) return;
  $('cMsg').value='';
  const u=document.createElement('div'); u.className='msg u'; u.textContent=m; $('chatBox').appendChild(u);
  const r = await fetch('/app/chat',{{method:'POST',headers:authH(),body:JSON.stringify({{user_id:'prueba_panel',message:m}})}});
  const d = await r.json();
  const b=document.createElement('div'); b.className='msg b'; b.textContent=d.reply||'Error'; $('chatBox').appendChild(b);
  $('chatBox').scrollTop=$('chatBox').scrollHeight; loadAll();
}};
$('expCsvBtn').onclick = async () => {{
  const r = await fetch('/app/finance/export', {{headers:authH()}});
  const csv = await r.text();
  const a = document.createElement('a'); a.href='data:text/csv;charset=utf-8,'+encodeURIComponent(csv); a.download='reporte_sii_kriolum.csv'; a.click();
}};
$('logoutBtn').onclick = () => {{ localStorage.removeItem('kriolum_token'); location.href='/login'; }};
loadAll();
</script></body></html>"""


def build_public_storefront_html(t: dict[str, Any]) -> str:
    name = _html.escape(t["business_name"])
    vert = _html.escape(t["vertical"])
    city = _html.escape(t["city"])
    tarifas = _html.escape(t["tarifas"]).replace("\n", "<br>")
    politicas = _html.escape(t["politicas"]).replace("\n", "<br>")
    wa = _html.escape(t["whatsapp"])
    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{name} · Información Oficial</title>{FONTS}
<style>{BASE_CSS}
  .wrap{{max-width:780px;margin:0 auto;padding:28px 18px 56px}}
  h1{{font-family:'Instrument Serif',serif;font-size:40px;font-weight:400;margin:8px 0 6px;line-height:1.1}}
</style></head>
<body><div class="wrap">
  <div style="font-size:11.5px;font-weight:600;text-transform:uppercase;letter-spacing:.08em;color:var(--forest)">{vert} · {city}</div>
  <h1>{name}</h1>
  <p style="color:var(--muted);margin:0 0 22px">Información oficial y condiciones vigentes del operador.</p>
  <div class="card" style="margin-bottom:14px"><h3 style="margin:0 0 8px;font-size:15px">Tarifas oficiales</h3><div style="font-size:14px">{tarifas}</div></div>
  <div class="card" style="margin-bottom:18px"><h3 style="margin:0 0 8px;font-size:15px">Políticas y seguridad</h3><div style="font-size:14px">{politicas}</div></div>
  <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center">
    <span style="font-size:13px;color:var(--muted)">Contacto oficial: <b>{wa or 'Consultar en panel'}</b></span>
    <a class="btn-out" href="/login" style="margin-left:auto">Acceso operadores</a>
  </div>
</div></body></html>"""
