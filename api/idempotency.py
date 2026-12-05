"""Idempotencia de webhooks: store con TTL en memoria, intercambiable por Redis."""

import threading
import time
from collections import OrderedDict
from collections.abc import Callable
from typing import Protocol

DEFAULT_TTL_SECONDS = 24 * 60 * 60
DEFAULT_MAX_ENTRIES = 100_000


def dedup_key(tenant_id: str, source: str, event_id: str) -> str:
    """Clave de deduplicación ``tenant_id:source:event_id``."""
    return f"{tenant_id}:{source}:{event_id}"


class IdempotencyStore(Protocol):
    """Contrato mínimo. Con Redis: ``claim`` = ``SET key 1 NX EX ttl``; ``release`` = ``DEL key``."""

    def claim(self, key: str) -> bool:
        """Reserva ``key``; devuelve ``False`` si ya estaba reservada (duplicado)."""

    def release(self, key: str) -> None:
        """Libera ``key`` (p. ej. tras un fallo) para permitir un reproceso."""


class InMemoryTTLStore:
    """Store en memoria con TTL, seguro entre hilos y con tope de entradas.

    Válido para un solo proceso: con varios workers o instancias cada proceso
    tiene su propia memoria, así que usa un store compartido (Redis) que
    implemente ``IdempotencyStore``.
    """

    def __init__(
        self,
        ttl_seconds: float = DEFAULT_TTL_SECONDS,
        max_entries: int = DEFAULT_MAX_ENTRIES,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._ttl = ttl_seconds
        self._max_entries = max_entries
        self._clock = clock
        self._expires_at: OrderedDict[str, float] = OrderedDict()
        self._lock = threading.Lock()

    def claim(self, key: str) -> bool:
        now = self._clock()
        with self._lock:
            self._evict(now)
            if key in self._expires_at:
                return False
            self._expires_at[key] = now + self._ttl
            return True

    def release(self, key: str) -> None:
        with self._lock:
            self._expires_at.pop(key, None)

    def _evict(self, now: float) -> None:
        # TTL constante: el orden de inserción coincide con el de expiración.
        while self._expires_at:
            oldest, expires_at = next(iter(self._expires_at.items()))
            if expires_at > now and len(self._expires_at) < self._max_entries:
                break
            del self._expires_at[oldest]
