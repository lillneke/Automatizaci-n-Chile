# Estándar de Arquitectura Senior — Ecosistema Jarvis & Automatización-Chile

## Principios obligatorios
- Prioriza escalabilidad, elasticidad, bajo costo operativo y mantenibilidad en producción.
- Usa solo SDKs oficiales (`anthropic` y `google-genai`) y `pydantic`; evita frameworks de agentes pesados salvo justificación explícita.
- Separa siempre ingesta rápida (webhooks `200 OK` en menos de 200 ms) de ejecución de LLMs (tareas en segundo plano / colas con clave de idempotencia).
- Diseña todo servicio con soporte multi-tenant (`tenant_id` / `client_id`) para aislar prompts, secretos y consumo de tokens por cliente.

## Reglas de modelos e IA (vigentes dic 2026)
- **Anthropic:**
  - Toda llamada a Claude pasa por `ask_claude()` de `anthropic_client.py`; no uses `messages.create` ni `response.content[0].text` fuera de esa capa.
  - Enrutamiento obligatorio por `tier`: `fast` → `claude-haiku-5-5` (siempre menos de 100K tokens) para triaje/clasificación/alto volumen; `balanced` → `claude-sonnet-5-5` para producción (por defecto); `complex` → `claude-opus-5-5` solo para escalamientos complejos.
  - Filtra SIEMPRE bloques `thinking` de `response.content` (extrae solo `block.type == "text"`) con `extract_text()`.
  - Usa **Prompt Caching** (`cache_control: {"type": "ephemeral"}`) en system prompts y definiciones de herramientas reutilizadas.
  - Usa **Batch API** para procesos asíncronos no urgentes (reportes, facturas, enriquecimiento, procesos nocturnos/offline).
  - Nunca habilites `inference_geo` US-only ni fast mode por defecto.
- **Google Gemini (`google-genai`):**
  - Nunca uses el SDK legacy `google-generativeai` ni modelos retirados (`gemini-2.5-*`, `gemini-4-argon`).
  - Usa `gemini-3.8-flash` para velocidad/búsqueda web y `gemini-4-neon` para multimodal complejo.

## Seguridad, confiabilidad y observabilidad
- Nunca hardcodees, imprimas, registres en logs ni commitees secretos (`ANTHROPIC_API_KEY`, `.env`, `st.secrets`, Replit Secrets). `.env` y `__pycache__/` deben estar en `.gitignore`; documenta las variables en `.env.example` sin valores.
- Nunca registres prompts ni respuestas en logs: solo métricas y metadatos.
- Protege todo endpoint privado en Replit con autenticación `X-API-KEY` (comparación en tiempo constante `hmac.compare_digest`); sin `JARVIS_SECRET` configurado, falla cerrado (401).
- Implementa reintentos con backoff exponencial + jitter en errores transitorios (`RateLimitError`, `APIConnectionError`/timeouts, `InternalServerError` y `APIStatusError` 429/500/502/503/504/529, máx. 3 intentos, respetando `Retry-After`) y validación estricta con Pydantic.
- Los callbacks salientes (`callback_url`) solo van por `https` (`http` únicamente con `ALLOW_INSECURE_CALLBACKS=true` en pruebas locales) y firmados con HMAC-SHA256 en `X-JARVIS-SIGNATURE`; si el LLM o la entrega fallan definitivamente, emite el log `dlq_failed_job`.
- Registra en logs estructurados (JSON): `tenant_id`, `model`, `input_tokens`, `output_tokens`, `cache_read_input_tokens`, `latency_ms` y `status`. Es el insumo FinOps por cliente.

## Estructura del repo
- `anthropic_client.py`: capa central LLM (`ask_claude`, `extract_text`). `structured_logging.py`: logs JSON (`get_logger`, `log_event`).
- `api/server.py`: FastAPI (`/health`, `/run`, `/webhooks/ingest`); `api/callbacks.py`: entrega firmada al `callback_url`; `api/idempotency.py`: store con TTL, reemplazable por Redis; `api/tenants.py`: carga de tenants.
- `config/tenants.json`: `system_prompt`, `default_tier`, `max_tokens` y `active` por cliente. Un cliente nuevo es una entrada nueva, sin tocar código.
- `ecosystem.json`: manifiesto (modelos, endpoints, orquestador); debe coincidir con el código, lo verifica `tests/test_core.py`.
- `requirements.txt`: solo runtime de producción; `requirements-dev.txt`: herramientas de desarrollo (`pytest`).
- `.github/workflows/ci-deploy.yml`: CI y notificación de deploy.

## Flujo de trabajo
- Antes de commitear: `python -m compileall -q .` y `pytest -q`. Los tests nunca llaman a Anthropic: simula el cliente con `unittest.mock`.
- Todo endpoint nuevo exige `X-API-KEY`, tests de `401`/`200`, y actualizar `ecosystem.json` y el README.
- Python tipado, módulos pequeños y docstrings concisos.
