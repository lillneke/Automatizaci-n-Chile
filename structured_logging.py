"""Logs JSON de una línea por evento, compartidos por la capa LLM y la API.

Registra solo métricas y metadatos: nunca prompts, respuestas ni secretos.
"""

import json
import logging
import os
import sys
from datetime import datetime, timezone
from typing import Any, TextIO

_LEVELS = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL,
}


class _StdoutHandler(logging.StreamHandler):
    """Escribe en el ``sys.stdout`` vigente en cada emisión (compatible con capturas de tests)."""

    def __init__(self) -> None:
        logging.Handler.__init__(self)

    @property
    def stream(self) -> TextIO:
        return sys.stdout


def get_logger(name: str) -> logging.Logger:
    """Devuelve un logger que imprime cada mensaje (ya en JSON) por stdout.

    El nivel se toma de ``LOG_LEVEL`` (por defecto ``INFO``).
    """
    logger = logging.getLogger(name)
    if not any(isinstance(handler, _StdoutHandler) for handler in logger.handlers):
        logger.addHandler(_StdoutHandler())
        logger.propagate = False
    logger.setLevel(_LEVELS.get(os.getenv("LOG_LEVEL", "").strip().upper(), logging.INFO))
    return logger


def log_event(logger: logging.Logger, event: str, *, level: int = logging.INFO, **fields: Any) -> None:
    """Emite una línea JSON con ``ts``, ``level``, ``event`` y los campos indicados."""
    if not logger.isEnabledFor(level):
        return
    record = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        "level": logging.getLevelName(level),
        "event": event,
        **fields,
    }
    logger.log(level, json.dumps(record, ensure_ascii=False, default=str))
