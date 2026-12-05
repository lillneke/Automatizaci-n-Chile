"""Carga y validación de la configuración multi-tenant (``config/tenants.json``)."""

from functools import lru_cache
from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from anthropic_client import Tier

TENANTS_PATH = Path(__file__).resolve().parent.parent / "config" / "tenants.json"

TenantId = Annotated[str, StringConstraints(pattern=r"^[a-z0-9][a-z0-9_-]{0,63}$")]


class TenantConfig(BaseModel):
    """Configuración de un cliente: prompt de sistema, tier por defecto y límites."""

    model_config = ConfigDict(extra="forbid")

    name: str | None = None
    system_prompt: str = Field(min_length=1)
    default_tier: Tier = "balanced"
    max_tokens: int = Field(default=1024, ge=1)
    active: bool = True


class TenantsFile(BaseModel):
    """Esquema raíz de ``config/tenants.json``."""

    model_config = ConfigDict(extra="forbid")

    version: int
    tenants: dict[TenantId, TenantConfig]


@lru_cache(maxsize=1)
def load_tenants(path: Path = TENANTS_PATH) -> TenantsFile:
    """Lee y valida ``tenants.json``; queda en caché, reinicia el proceso para recargarlo."""
    return TenantsFile.model_validate_json(path.read_text(encoding="utf-8"))
