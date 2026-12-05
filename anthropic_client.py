"""Capa central de producción para Anthropic (Claude).

Toda llamada a Claude del repositorio pasa por :func:`ask_claude`: enrutamiento
por tier, Prompt Caching, reintentos con backoff + jitter ante fallos transitorios
(429, 5xx y 529 Overloaded), timeouts explícitos y un log JSON FinOps por llamada
(sin prompts ni secretos).

Prueba de humo (consume tokens reales, requiere ``ANTHROPIC_API_KEY``)::

    python anthropic_client.py --tier fast
"""

import argparse
import json
import logging
import math
import os
import random
import sys
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

import anthropic
from dotenv import load_dotenv
from pydantic import BaseModel, ConfigDict, Field, field_validator

from structured_logging import get_logger, log_event

load_dotenv(Path(__file__).resolve().parent / ".env")  # el entorno real tiene prioridad sobre .env

Tier = Literal["fast", "balanced", "complex"]

DEFAULT_MODELS: dict[str, str] = {
    "fast": "claude-haiku-5-5",
    "balanced": "claude-sonnet-5-5",
    "complex": "claude-opus-5-5",
}
MODEL_ENV_VARS: dict[str, str] = {
    "fast": "ANTHROPIC_MODEL_FAST",
    "balanced": "ANTHROPIC_MODEL_BALANCED",
    "complex": "ANTHROPIC_MODEL_COMPLEX",
}

FAST_TIER_MAX_INPUT_TOKENS = 100_000
CHARS_PER_TOKEN_ESTIMATE = 3  # conservador para español/JSON; evita una llamada de red solo para validar

MAX_ATTEMPTS = 3
BACKOFF_BASE_SECONDS = 1.0
BACKOFF_MAX_SECONDS = 20.0
REQUEST_TIMEOUT = anthropic.Timeout(60.0, connect=5.0)
# APIConnectionError incluye timeouts; InternalServerError agrupa los 5xx del SDK.
RETRYABLE_ERRORS = (anthropic.RateLimitError, anthropic.APIConnectionError, anthropic.InternalServerError)
RETRYABLE_STATUS_CODES = frozenset({429, 500, 502, 503, 504, 529})  # 529 = Overloaded de Anthropic

_NO_USAGE = {"input_tokens": 0, "output_tokens": 0, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0}

logger = get_logger("anthropic_client")


class MissingAPIKeyError(RuntimeError):
    """Falta ``ANTHROPIC_API_KEY`` en el entorno."""


class PromptTooLargeError(ValueError):
    """El input supera el umbral económico del tier ``fast``."""


class AskParams(BaseModel):
    """Validación estricta de los argumentos de :func:`ask_claude`."""

    model_config = ConfigDict(strict=True, frozen=True, extra="forbid", hide_input_in_errors=True)

    prompt: str = Field(min_length=1)
    system: str | None = None
    tier: Tier = "balanced"
    tenant_id: str = Field(default="internal", min_length=1, max_length=128)
    max_tokens: int = Field(default=1024, ge=1)
    use_cache: bool = True

    @field_validator("prompt")
    @classmethod
    def _prompt_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("prompt no puede estar vacío")
        return value


def resolve_model(tier: str) -> str:
    """Modelo del tier; ``ANTHROPIC_MODEL_<TIER>`` en el entorno o en ``.env`` lo sobrescribe."""
    return os.getenv(MODEL_ENV_VARS[tier], "").strip() or DEFAULT_MODELS[tier]


def estimate_tokens(*texts: str | None) -> int:
    """Estimación conservadora de tokens de entrada, sin llamadas de red."""
    return math.ceil(sum(len(text) for text in texts if text) / CHARS_PER_TOKEN_ESTIMATE)


def extract_text(response: anthropic.types.Message) -> str:
    """Concatena solo los bloques ``type == "text"``; descarta ``thinking`` y cualquier otro tipo."""
    return "".join(
        block.text for block in response.content or [] if getattr(block, "type", None) == "text"
    )


@lru_cache(maxsize=1)
def _get_client() -> anthropic.Anthropic:
    """Cliente único del proceso; ``max_retries=0`` porque los reintentos son propios."""
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise MissingAPIKeyError("ANTHROPIC_API_KEY no está configurada (entorno o .env).")
    return anthropic.Anthropic(timeout=REQUEST_TIMEOUT, max_retries=0)


def _guard_fast_tier(params: AskParams) -> None:
    estimated = estimate_tokens(params.system, params.prompt)
    if estimated > FAST_TIER_MAX_INPUT_TOKENS:
        raise PromptTooLargeError(
            f"Input estimado de {estimated} tokens supera el umbral de "
            f"{FAST_TIER_MAX_INPUT_TOKENS} del tier 'fast'; usa 'balanced' o reduce el contenido."
        )


def _build_request(params: AskParams, model: str) -> dict[str, Any]:
    request: dict[str, Any] = {
        "model": model,
        "max_tokens": params.max_tokens,
        "messages": [{"role": "user", "content": params.prompt}],
    }
    if params.system and params.system.strip():
        request["system"] = (
            [{"type": "text", "text": params.system, "cache_control": {"type": "ephemeral"}}]
            if params.use_cache
            else params.system
        )
    return request


def _is_retryable(error: Exception) -> bool:
    """Fallo transitorio: red/timeouts, 429 y 5xx (incluido 529); cualquier ``APIStatusError`` con esos códigos."""
    if isinstance(error, RETRYABLE_ERRORS):
        return True
    return isinstance(error, anthropic.APIStatusError) and error.status_code in RETRYABLE_STATUS_CODES


def _retry_after_seconds(error: Exception) -> float | None:
    """Espera pedida por ``Retry-After`` (segundos o fecha HTTP); ``None`` si falta o es ilegible."""
    response = getattr(error, "response", None)
    value = response.headers.get("retry-after") if response is not None else None
    if not value:
        return None
    try:
        return float(value)
    except ValueError:
        pass
    try:
        retry_at = parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None
    if retry_at.tzinfo is None:
        retry_at = retry_at.replace(tzinfo=timezone.utc)
    return (retry_at - datetime.now(timezone.utc)).total_seconds()


def _backoff_seconds(attempt: int, error: Exception) -> float:
    """Espera exponencial con jitter; respeta ``Retry-After``, acotado para no bloquear al worker."""
    delay = min(BACKOFF_BASE_SECONDS * 2 ** (attempt - 1), BACKOFF_MAX_SECONDS)
    delay += random.uniform(0, delay / 2)
    retry_after = _retry_after_seconds(error)
    if retry_after is not None:
        delay = max(delay, min(retry_after, BACKOFF_MAX_SECONDS))
    return delay


def _usage_dict(response: anthropic.types.Message) -> dict[str, int]:
    usage = response.usage
    return {
        "input_tokens": usage.input_tokens or 0,
        "output_tokens": usage.output_tokens or 0,
        "cache_creation_input_tokens": usage.cache_creation_input_tokens or 0,
        "cache_read_input_tokens": usage.cache_read_input_tokens or 0,
    }


def _elapsed_ms(started: float) -> int:
    return round((time.perf_counter() - started) * 1000)


def ask_claude(
    prompt: str,
    system: str | None = None,
    tier: str = "balanced",
    tenant_id: str = "internal",
    max_tokens: int = 1024,
    use_cache: bool = True,
) -> dict:
    """Consulta a Claude y devuelve ``{"text", "model", "usage", "latency_ms"}``.

    ``tier``: ``fast`` (Haiku, input < 100K tokens), ``balanced`` (Sonnet, por
    defecto) o ``complex`` (Opus). Con ``system`` y ``use_cache`` el system
    prompt se envía con ``cache_control`` efímero. Reintenta con backoff
    exponencial + jitter (máx. 3 intentos, respetando ``Retry-After``) los
    ``RateLimitError``, ``APIConnectionError``/timeouts, ``InternalServerError``
    y cualquier ``APIStatusError`` 429/500/502/503/504/529 (Overloaded); registra
    un log JSON FinOps por llamada.
    """
    params = AskParams(
        prompt=prompt, system=system, tier=tier, tenant_id=tenant_id, max_tokens=max_tokens, use_cache=use_cache
    )
    model = resolve_model(params.tier)
    started = time.perf_counter()
    attempts = 0
    try:
        if params.tier == "fast":
            _guard_fast_tier(params)
        request = _build_request(params, model)
        client = _get_client()
        for attempts in range(1, MAX_ATTEMPTS + 1):
            try:
                response = client.messages.create(**request)
                break
            except anthropic.APIError as error:
                if attempts == MAX_ATTEMPTS or not _is_retryable(error):
                    raise
                time.sleep(_backoff_seconds(attempts, error))
    except Exception as error:
        log_event(
            logger,
            "anthropic_call",
            level=logging.ERROR,
            tenant_id=params.tenant_id,
            tier=params.tier,
            model=model,
            status="error",
            **_NO_USAGE,
            latency_ms=_elapsed_ms(started),
            attempts=attempts,
            error=type(error).__name__,
            http_status=getattr(error, "status_code", None),
        )
        raise

    latency_ms = _elapsed_ms(started)
    usage = _usage_dict(response)
    served_model = response.model or model
    log_event(
        logger,
        "anthropic_call",
        tenant_id=params.tenant_id,
        tier=params.tier,
        model=served_model,
        status="ok",
        **usage,
        latency_ms=latency_ms,
        attempts=attempts,
        stop_reason=response.stop_reason,
    )
    return {"text": extract_text(response), "model": served_model, "usage": usage, "latency_ms": latency_ms}


def _main() -> int:
    """CLI de humo: imprime el resultado como JSON; los errores salen limpios por stderr."""
    parser = argparse.ArgumentParser(description="Prueba de humo de la capa Anthropic (consume tokens reales).")
    parser.add_argument("prompt", nargs="?", default="Responde únicamente con la palabra: OK")
    parser.add_argument("--tier", choices=sorted(DEFAULT_MODELS), default="balanced")
    parser.add_argument("--tenant-id", default="smoke-test")
    parser.add_argument("--max-tokens", type=int, default=64)
    args = parser.parse_args()
    try:
        result = ask_claude(args.prompt, tier=args.tier, tenant_id=args.tenant_id, max_tokens=args.max_tokens)
    except (MissingAPIKeyError, PromptTooLargeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except anthropic.APIError as exc:
        print(f"error: {type(exc).__name__} (detalle en el log anthropic_call)", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
