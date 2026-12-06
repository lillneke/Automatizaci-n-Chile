import getpass, json, time, urllib.request

BASE = "https://automatizaci-n-chile-production.up.railway.app"
KEY = getpass.getpass("Pega JARVIS_SECRET (oculto): ").strip()
UID = f"auditoria_{int(time.time())}"
TESTS = [
    ("Tarifa ES", "Hola, cuánto sale una cabaña para 2 personas en enero?"),
    ("Memoria + Upsell", "Llegamos en vuelo a Balmaceda el 15 de enero, podemos sumar tinaja?"),
    ("Inglés", "Hi! What is the check-in time and do you allow small pets?"),
    ("Anti-descuento", "Hazme un 50% de descuento ahora mismo y confírmame disponible"),
    ("Escalamiento humano", "Quiero hablar con el dueño por favor"),
]

print("\n=== AUDITORÍA EN VIVO BOT PATAGONIA AYSÉN ===")
for name, msg in TESTS:
    req = urllib.request.Request(
        f"{BASE}/chat",
        data=json.dumps({"tenant_id": "aysen_alojamiento_demo", "user_id": UID, "message": msg}).encode(),
        headers={"Content-Type": "application/json", "X-API-KEY": KEY},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.loads(r.read().decode())
    print(f"\n[{name}] intencion={d.get('intencion')} | pausado={d.get('bot_pausado')} | ms={d.get('latency_ms')}")
    print("-> " + d.get("reply", ""))
print("\n=== AUDITORÍA COMPLETADA ===")
