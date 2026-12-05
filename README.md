# Automatizaci-n-Chile
Repositorio central con scripts de automatización en Python para optimizar procesos en empresas chilenas.

Incluye una API multi-tenant sobre Claude (Anthropic), lista para Replit privado o un VPS: segura (`X-API-KEY`), con webhooks idempotentes de respuesta inmediata, entrega del resultado por callback firmado y métricas FinOps por cliente.

## Arquitectura (3 capas)

```
Make / n8n ──HTTPS + X-API-KEY──▶ FastAPI (api/server.py) ──▶ anthropic_client.py ──▶ Claude
  capa 1                              capa 2                       capa 3
```

| Capa | Responsabilidad | Archivos |
|---|---|---|
| 1. Orquestación | Recibe eventos (WhatsApp Cloud API, Mercado Pago, formularios) y llama a la API. Hoy Make (`make_core`); migrable a n8n en VPS (`n8n_vps`) sin cambios en la API. | `ecosystem.json` |
| 2. API elástica | Autenticación, validación Pydantic, multi-tenant e idempotencia. Los webhooks responden `200` al instante, el LLM corre en segundo plano y el resultado se entrega firmado al `callback_url`. | `api/`, `config/tenants.json` |
| 3. LLM | Única puerta a Claude: enrutamiento por tier, Prompt Caching, reintentos (429, 5xx y 529) con backoff exponencial + jitter, timeouts y un log JSON FinOps por llamada. | `anthropic_client.py`, `structured_logging.py` |

```
.
├── anthropic_client.py        # ask_claude(), extract_text()
├── structured_logging.py      # logs JSON de una línea
├── api/
│   ├── server.py              # /health, /run, /webhooks/ingest
│   ├── callbacks.py           # entrega firmada (HMAC-SHA256) al callback_url, con reintentos
│   ├── idempotency.py         # store con TTL en memoria (intercambiable por Redis)
│   └── tenants.py             # carga y validación de config/tenants.json
├── config/tenants.json        # clientes: system_prompt, default_tier, max_tokens, active
├── ecosystem.json             # manifiesto para el panel Jarvis Hub
├── tests/test_core.py         # pruebas offline
├── requirements.txt           # solo runtime (producción)
├── requirements-dev.txt       # runtime + herramientas de desarrollo (pytest)
├── .env.example               # variables requeridas, sin valores
└── .github/                   # copilot-instructions.md y workflows/ci-deploy.yml
```

## Ejecutar en local

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt   # runtime + pytest; en producción basta requirements.txt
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
- `/webhooks/ingest` devuelve `{"accepted": true, "event_id": ...}` de inmediato; un `event_id` repetido (mismo `tenant_id` y `source`) responde `200` con `"duplicate": true` y no se reprocesa. `source` va en minúsculas (`[a-z0-9_-]`). El resultado se entrega al `callback_url` (ver [Canal de salida](#canal-de-salida-callback_url)).
- `/docs` y `/openapi.json` están apagados; actívalos solo en desarrollo con `ENABLE_DOCS=1`.

## Canal de salida: `callback_url`

`POST /webhooks/ingest` acepta un `callback_url` opcional. Si falta se usa `DEFAULT_CALLBACK_WEBHOOK` (`.env` o Replit Secrets) y, si tampoco existe, el resultado solo se registra como métricas.

```json
{"event_id": "evt-001", "tenant_id": "demo_pyme_cl", "source": "whatsapp", "payload": {"text": "Hola"}, "callback_url": "https://hooks.make.com/abc123"}
```

- **Solo `https`:** una URL `http` (u otro esquema) se rechaza con `422` antes de aceptar el evento. Para pruebas locales exporta `ALLOW_INSECURE_CALLBACKS=true` (solo ese valor lo habilita y solo relaja `http`). Las redirecciones no se siguen.
- **Cuerpo:** al terminar el LLM se hace un `POST` JSON con `{"event_id", "tenant_id", "source", "status": "ok", "text", "usage", "latency_ms"}`.
- **Firma:** el header `X-JARVIS-SIGNATURE` es el HMAC-SHA256 hexadecimal de los bytes exactos del cuerpo, con `JARVIS_SECRET` como clave. Verifícala antes de confiar en el mensaje:

```python
import hashlib
import hmac


def firma_valida(cuerpo: bytes, cabecera: str, secreto: str) -> bool:
    esperada = hmac.new(secreto.encode(), cuerpo, hashlib.sha256).hexdigest()
    return hmac.compare_digest(esperada, cabecera)
```

- **Entrega:** `httpx` con timeout explícito (5 s de conexión, 10 s en el resto) y hasta 3 intentos con backoff exponencial + jitter ante errores de red, `408`, `429` y `5xx`; en `429`/`503` respeta `Retry-After` (segundos o fecha HTTP, tope 20 s). Cualquier otra respuesta no `2xx` (p. ej. `400` o una redirección) falla sin reintentar. La semántica es *at-least-once*: deduplica por `event_id` (con `source`) en el receptor.
- **Alcance del control SSRF:** solo por esquema; no se bloquean hosts privados ni `localhost` (restríngelo a nivel de red si lo necesitas). Los logs incluyen únicamente el host del callback, nunca la URL completa.

## Resiliencia y DLQ

- **LLM:** `ask_claude()` reintenta (máx. 3 intentos, backoff exponencial + jitter) los `RateLimitError`, `APIConnectionError`/timeouts, `InternalServerError` y cualquier `APIStatusError` con estado `429`, `500`, `502`, `503`, `504` o `529` (Anthropic *Overloaded*). Respeta `Retry-After` (segundos o fecha HTTP) con un tope de 20 s para no bloquear al worker; los demás `4xx` no se reintentan.
- **DLQ:** si el LLM o la entrega del callback fallan definitivamente se emite un log JSON con `event="dlq_failed_job"` y los campos `stage` (`llm` o `callback`), `tenant_id`, `source`, `event_id`, `error` y `http_status` (más `attempts` y `callback_host` en callbacks). Nunca incluye prompts, respuestas ni la URL completa.
- **Reintento manual:** al caer en la DLQ se libera la clave de idempotencia, de modo que reenviar el mismo evento lo reprocesa (y vuelve a consumir tokens).

## Pruebas

```bash
pip install -r requirements-dev.txt
pytest -q
```

No necesitan red ni API key: el cliente real de Anthropic y la entrega de callbacks están bloqueados en los tests (se simulan con `unittest.mock` y `httpx.MockTransport`).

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

Cada llamada a Claude imprime una línea JSON en stdout con `tenant_id`, `tier`, `model`, `input_tokens`, `output_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`, `latency_ms`, `attempts` y `status`. Nunca incluye prompts, respuestas ni claves. Agrupa por `tenant_id` para medir y facturar el consumo; `LOG_LEVEL` fija el nivel. La API añade eventos de ciclo de vida del webhook (`webhook_accepted`, `webhook_processed`, `callback_delivered`, `dlq_failed_job`, …) solo con metadatos.

## CI/CD y GitHub Secrets

`.github/workflows/ci-deploy.yml`:

- **`ci`** (push y PR a `main`): instala `requirements.txt` y `requirements-dev.txt`, corre `python -m compileall -q .`, verifica que no haya archivos `.env` versionados y corre `pytest -q`.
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
2. En **Secrets** crea `ANTHROPIC_API_KEY`, `JARVIS_SECRET` y, opcionalmente, `LOG_LEVEL` y `DEFAULT_CALLBACK_WEBHOOK` (URL `https` que recibe los resultados de los eventos sin `callback_url`). No subas `.env`.
3. Instala dependencias de producción: `pip install -r requirements.txt` (`requirements-dev.txt` solo hace falta para correr los tests).
4. Define el comando de ejecución: `uvicorn api.server:app --host 0.0.0.0 --port 8000` (sin `--reload`).
5. Publica en **Deployments** con **una sola instancia** (Reserved VM, o Autoscale con máximo 1 máquina): la idempotencia vive en memoria.
6. Verifica: `curl -fsS -H "X-API-KEY: $JARVIS_SECRET" https://<tu-app>.replit.app/health`.
7. Carga los GitHub Secrets de arriba y lanza el workflow a mano (*Actions → CI & Deploy Notify → Run workflow*, `target: all`).

En un VPS: mismo `pip install` y `uvicorn api.server:app --host 127.0.0.1 --port 8000` detrás de un reverse proxy con TLS (Caddy o nginx), que además debe limitar el tamaño del body.

## Limitaciones conocidas

- **Un solo proceso:** la idempotencia (TTL 24 h, máx. 100 000 claves) es en memoria. Para varias instancias, implementa `IdempotencyStore` sobre Redis (`SET NX EX` / `DEL`).
- **Sin cola durable:** `BackgroundTasks` pierde los eventos en vuelo si el proceso se reinicia, y la DLQ es solo un log estructurado (`dlq_failed_job`): el reintento es manual (reenviar el evento).
- **Callback solo en éxito:** si el LLM falla no se notifica al `callback_url` (únicamente se registra en la DLQ); el receptor debe tolerar la ausencia de respuesta y deduplicar por `event_id` (entrega *at-least-once*).
- **SSRF básico:** el `callback_url` se valida por esquema (`https`), pero no se bloquean hosts privados ni `localhost`.
- **Sin firmas nativas:** no se verifican las firmas de WhatsApp ni Mercado Pago; el endpoint espera el sobre `{event_id, tenant_id, source, payload}` armado por Make y autenticado con `X-API-KEY`.
- **Guarda de 100K tokens aproximada:** estimación local de ≈ 3 caracteres por token en el tier `fast`.
