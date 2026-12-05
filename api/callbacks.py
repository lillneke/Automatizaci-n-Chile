"""Canal de salida de ``/webhooks/ingest``: entrega firmada del resultado al ``callback_url``.

Solo ``https`` (``http`` únicamente con ``ALLOW_INSECURE_CALLBACKS=true``, para pruebas locales) y sin
seguir redirecciones. El cuerpo JSON se firma con HMAC-SHA256 usando ``JARVIS_SECRET``; la firma
(hexadecimal, sobre los bytes exactos enviados) viaja en ``X-JARVIS-SIGNATURE``.
"""

import hashlib
import hmac
import os
import random
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

import httpx
from pydantic import HttpUrl, TypeAdapter

SIGNATURE_HEADER = "X-JARVIS-SIGNATURE"
CALLBACK_TIMEOUT = httpx.Timeout(10.0, connect=5.0)
MAX_ATTEMPTS = 3
BACKOFF_BASE_SECONDS = 1.0
BACKOFF_MAX_SECONDS = 10.0
RETRY_AFTER_MAX_SECONDS = 20.0
RETRY_AFTER_STATUS_CODES = frozenset({429, 503})
RETRYABLE_STATUS_CODES = frozenset({408, 429})  # además de todo 5xx

_URL_ADAPTER = TypeAdapter(HttpUrl)


@dataclass(frozen=True)
class DeliveryResult:
    """Resultado de una entrega: intentos usados y, si falló, el último estado HTTP o el tipo de error."""

    delivered: bool
    attempts: int
    http_status: int | None = None
    error: str | None = None


def allow_insecure_callbacks() -> bool:
    """``True`` solo con ``ALLOW_INSECURE_CALLBACKS=true``; se lee en cada llamada."""
    return os.getenv("ALLOW_INSECURE_CALLBACKS", "").strip().lower() == "true"


def ensure_secure_callback_url(url: HttpUrl) -> HttpUrl:
    """Exige ``https`` (``http`` solo con ``ALLOW_INSECURE_CALLBACKS=true``); lanza ``ValueError`` si no."""
    if url.scheme == "https" or (url.scheme == "http" and allow_insecure_callbacks()):
        return url
    raise ValueError("callback_url debe usar https (http solo con ALLOW_INSECURE_CALLBACKS=true en pruebas locales)")


def default_callback_url() -> HttpUrl | None:
    """``DEFAULT_CALLBACK_WEBHOOK`` validado: ``None`` si no está definido, ``ValueError`` si es inválido/inseguro."""
    raw = os.getenv("DEFAULT_CALLBACK_WEBHOOK", "").strip()
    return ensure_secure_callback_url(_URL_ADAPTER.validate_python(raw)) if raw else None


def resolve_callback_url(explicit: HttpUrl | None) -> HttpUrl | None:
    """``callback_url`` del evento (ya validada) o, si falta, ``DEFAULT_CALLBACK_WEBHOOK``."""
    return explicit if explicit is not None else default_callback_url()


def sign_body(body: bytes, secret: str) -> str:
    """HMAC-SHA256 hexadecimal del cuerpo exacto: el valor de ``X-JARVIS-SIGNATURE``."""
    return hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()


def _callback_client() -> httpx.Client:
    """Cliente de una entrega: timeout explícito y sin redirecciones (los tests lo sustituyen)."""
    return httpx.Client(timeout=CALLBACK_TIMEOUT, follow_redirects=False)


def _is_retryable_status(status: int) -> bool:
    return status in RETRYABLE_STATUS_CODES or status >= 500


def _backoff_seconds(attempt: int) -> float:
    delay = min(BACKOFF_BASE_SECONDS * 2 ** (attempt - 1), BACKOFF_MAX_SECONDS)
    return delay + random.uniform(0, delay / 2)


def _retry_after_seconds(value: str | None) -> float | None:
    """``Retry-After`` (segundos o fecha HTTP); ``None`` si falta o es ilegible."""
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


def _wait_seconds(attempt: int, status: int | None, retry_after: str | None) -> float:
    """Backoff exponencial; en 429/503 respeta ``Retry-After`` con tope de 20 s."""
    delay = _backoff_seconds(attempt)
    requested = _retry_after_seconds(retry_after) if status in RETRY_AFTER_STATUS_CODES else None
    if requested is not None:
        delay = max(delay, min(requested, RETRY_AFTER_MAX_SECONDS))
    return delay


def deliver_callback(url: HttpUrl, body: bytes, secret: str) -> DeliveryResult:
    """POST firmado de ``body`` (JSON) a ``url``; hasta 3 intentos con backoff exponencial + jitter (respeta ``Retry-After`` en 429/503, tope 20 s).

    Reintenta errores de red/timeouts y respuestas 408, 429 y 5xx; cualquier otra respuesta no 2xx
    (4xx, 3xx) falla de inmediato. No lanza por fallos HTTP ni guarda el cuerpo de la respuesta.
    """
    if not secret:
        return DeliveryResult(delivered=False, attempts=0, error="MissingSecret")
    headers = {"Content-Type": "application/json", SIGNATURE_HEADER: sign_body(body, secret)}
    result = DeliveryResult(delivered=False, attempts=0)
    status: int | None = None
    retry_after: str | None = None
    with _callback_client() as client:
        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                # stream: el cuerpo de la respuesta (destino no confiable) nunca se lee en memoria
                with client.stream("POST", str(url), content=body, headers=headers) as response:
                    status = response.status_code
                    retry_after = response.headers.get("retry-after")
            except httpx.TransportError as error:  # timeouts, red y protocolo: transitorios
                status = None
                result = DeliveryResult(delivered=False, attempts=attempt, error=type(error).__name__)
            except httpx.HTTPError as error:
                return DeliveryResult(delivered=False, attempts=attempt, error=type(error).__name__)
            else:
                if 200 <= status < 300:
                    return DeliveryResult(delivered=True, attempts=attempt, http_status=status)
                result = DeliveryResult(delivered=False, attempts=attempt, http_status=status, error="HTTPStatusError")
                if not _is_retryable_status(status):
                    return result
            if attempt < MAX_ATTEMPTS:
                time.sleep(_wait_seconds(attempt, status, retry_after))
    return result
