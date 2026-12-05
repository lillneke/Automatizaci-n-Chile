# Automatizaci-n-Chile
Repositorio central con scripts de automatización en Python para optimizar procesos en empresas chilenas.

Incluye una API multi-tenant sobre Claude (Anthropic), lista para Replit privado o un VPS: segura (`X-API-KEY`), con webhooks idempotentes de respuesta inmediata y métricas FinOps por cliente.

## Arquitectura (3 capas)

```
Make / n8n ──HTTPS + X-API-KEY──▶ FastAPI (api/server.py) ──▶ anthropic_client.py ──▶ Claude
  capa 1                              capa 2                       capa 3
```

| Capa | Responsabilidad | Archivos |
|---|---|---|
| 1. Orquestación | Recibe eventos (WhatsApp Cloud API, Mercado Pago, formularios) y llama a la API. Hoy Make (`make_core`); migrable a n8n en VPS (`n8n_vps`) sin cambios en la API. | `ecosystem.json` |
| 2. API elástica | Autenticación, validación Pydantic, multi-tenant e idempotencia. Los webhooks responden `200` al instante y el LLM corre en segundo plano. | `api/`, `config/tenants.json` |
| 3. LLM | Única puerta a Claude: enrutamiento por tier, Prompt Caching, reintentos con backoff, timeouts y un log JSON FinOps por llamada. | `anthropic_client.py`, `structured_logging.py` |

```
.
├── anthropic_client.py        # ask_claude(), extract_text()
├── structured_logging.py      # logs JSON de una línea
├── api/
│   ├── server.py              # /health, /run, /webhooks/ingest
│   ├── idempotency.py         # store con TTL en memoria (intercambiable por Redis)
│   └── tenants.py             # carga y validación de config/tenants.json
├── config/tenants.json        # clientes: system_prompt, default_tier, max_tokens, active
├── ecosystem.json             # manifiesto para el panel Jarvis Hub
├── tests/test_core.py         # pruebas offline
├── .env.example               # variables requeridas, sin valores
└── .github/                   # copilot-instructions.md y workflows/ci-deploy.yml
```

## Ejecutar en local

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # completa ANTHROPIC_API_KEY y JARVIS_SECRET (.env está en .gitignore)
uvicorn api.server:app --reload
```

Genera un secreto con `python -c "import secrets; print(secrets.token_urlsafe(48))"`. Para probar, exporta el mismo valor en tu shell (`export JARVIS_SECRET=...`):

```bash
curl -s localhost:8000/health -H "X-API-KEY: $JARVIS_SECRET"

curl -s localhost:8000/run -H "X-API-KEY: $JARVIS_SECRET" -H "Content-Type: application/json" \
  -d '{"tenant_id": "internal", "prompt": "Explica en una línea qué es un RUT", "tier": "fast"}'

curl -s localhost:8000/webhooks/ingest -H "X-API-KEY: $JARVIS_SECRET" -H "Content-Type: application/json" \
  -d '{"event_id": "evt-001", "tenant_id": "demo_pyme_cl", "source": "whatsapp", "payload": {"text": "Hola, ¿atienden hoy?"}}'
```

- Todas las rutas exigen `X-API-KEY` y responden `401` si falta o no coincide con `JARVIS_SECRET` (sin `JARVIS_SECRET` configurado rechazan todo).
- `/run` devuelve `text`, `model`, `usage` (tokens, incl. caché) y `latency_ms`.
- `/webhooks/ingest` devuelve `{"accepted": true, "event_id": ...}` de inmediato; un `event_id` repetido (mismo `tenant_id` y `source`) responde `200` con `"duplicate": true` y no se reprocesa. `source` va en minúsculas (`[a-z0-9_-]`).
- `/docs` y `/openapi.json` están apagados; actívalos solo en desarrollo con `ENABLE_DOCS=1`.

## Pruebas

```bash
pytest -q
```

No necesitan red ni API key: el cliente real de Anthropic está bloqueado en los tests y se simula con `unittest.mock`.

## Tenants y tiers

Cada cliente es una entrada de `config/tenants.json` (clave en minúsculas `[a-z0-9_-]`, máx. 64 caracteres). Copia `demo_pyme_cl` como plantilla:

```json
"mi_cliente": {
  "name": "Mi Cliente SpA",
  "system_prompt": "Eres el asistente de ...",
  "default_tier": "fast",
  "max_tokens": 512,
  "active": true
}
```

`active: false` responde `403` y un `tenant_id` desconocido, `404`. El archivo se valida al arrancar (si es inválido la API no inicia) y se carga una vez: reinicia para aplicar cambios.

| `tier` | Modelo | Uso |
|---|---|---|
| `fast` | `claude-haiku-5-5` | triaje y alto volumen; el input debe ser < 100K tokens (estimado; si no, `413`) |
| `balanced` | `claude-sonnet-5-5` | producción (por defecto) |
| `complex` | `claude-opus-5-5` | solo escalamientos complejos |

Puedes sobrescribir cada modelo con `ANTHROPIC_MODEL_FAST`, `ANTHROPIC_MODEL_BALANCED` y `ANTHROPIC_MODEL_COMPLEX`.

## FinOps y logs

Cada llamada a Claude imprime una línea JSON en stdout con `tenant_id`, `tier`, `model`, `input_tokens`, `output_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`, `latency_ms`, `attempts` y `status`. Nunca incluye prompts, respuestas ni claves. Agrupa por `tenant_id` para medir y facturar el consumo; `LOG_LEVEL` fija el nivel.

## CI/CD y GitHub Secrets

`.github/workflows/ci-deploy.yml`:

- **`ci`** (push y PR a `main`): instala dependencias, `python -m compileall -q .`, verifica que no haya archivos `.env` versionados y corre `pytest -q`.
- **`deploy-notify`** (tras `ci`; solo en `main` o manual con `target` = `replit` | `make` | `all`): verifica `GET /health` en Replit y notifica a Make `{event, target, commit}`. Si falta algún secret, avisa con `::warning::` y termina en verde.

Secrets a cargar en *Settings → Secrets and variables → Actions* (o `gh secret set <NOMBRE> --repo lillneke/Automatizaci-n-Chile`):

| Secret | Valor |
|---|---|
| `REPLIT_HEALTH_URL` | URL completa del health check, p. ej. `https://<app>.replit.app/health` |
| `JARVIS_SECRET` | El mismo valor que `JARVIS_SECRET` en Replit |
| `MAKE_DEPLOY_WEBHOOK` | URL del webhook de Make que recibe el aviso de deploy |

`ANTHROPIC_API_KEY` **no** va en GitHub (el CI no llama a Anthropic): solo en Replit Secrets o en tu `.env` local.

## Despliegue en Replit privado

1. Importa este repositorio en Replit (desde GitHub) como proyecto privado.
2. En **Secrets** crea `ANTHROPIC_API_KEY`, `JARVIS_SECRET` y, opcionalmente, `LOG_LEVEL`. No subas `.env`.
3. Instala dependencias: `pip install -r requirements.txt`.
4. Define el comando de ejecución: `uvicorn api.server:app --host 0.0.0.0 --port 8000` (sin `--reload`).
5. Publica en **Deployments** con **una sola instancia** (Reserved VM, o Autoscale con máximo 1 máquina): la idempotencia vive en memoria.
6. Verifica: `curl -fsS -H "X-API-KEY: $JARVIS_SECRET" https://<tu-app>.replit.app/health`.
7. Carga los GitHub Secrets de arriba y lanza el workflow a mano (*Actions → CI & Deploy Notify → Run workflow*, `target: all`).

En un VPS: mismo `pip install` y `uvicorn api.server:app --host 127.0.0.1 --port 8000` detrás de un reverse proxy con TLS (Caddy o nginx), que además debe limitar el tamaño del body.

## Limitaciones conocidas

- **Un solo proceso:** la idempotencia (TTL 24 h, máx. 100 000 claves) es en memoria. Para varias instancias, implementa `IdempotencyStore` sobre Redis (`SET NX EX` / `DEL`).
- **Sin cola durable:** `BackgroundTasks` pierde los eventos en vuelo si el proceso se reinicia.
- **Sin canal de salida:** el resultado del LLM en `/webhooks/ingest` solo se registra como métricas; falta el callback (p. ej. responder por WhatsApp vía Make).
- **Sin firmas nativas:** no se verifican las firmas de WhatsApp ni Mercado Pago; el endpoint espera el sobre `{event_id, tenant_id, source, payload}` armado por Make y autenticado con `X-API-KEY`.
- **Reintentos acotados:** solo `RateLimitError` y `APIConnectionError` (máx. 3 intentos); los errores 5xx/529 no se reintentan.
- **Guarda de 100K tokens aproximada:** estimación local de ≈ 3 caracteres por token en el tier `fast`.
- **Dependencias:** `pytest` y `httpx` están en `requirements.txt` por requerimiento; en producción conviene separarlas en un `requirements-dev.txt`.
