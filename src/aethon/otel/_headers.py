"""The three OpenObserve headers a service sends with its OTLP export: the root user and the organization from the environment (canonical identifiers), the password from Vault at the call (or from the environment when aethon-vault is not installed)."""

from __future__ import annotations

import base64
import os

try:  # aethon-vault is optional: without it the password comes from the environment
    from aethon.vault import vault_secret
except ImportError:  # pragma: no cover - exercised only when aethon-vault is absent

    def vault_secret(name: str) -> str:
        """Fallback when aethon-vault is not installed: read the secret from the environment."""
        return os.environ[name]


def openobserve_headers() -> dict[str, str]:
    user = os.environ["OPENOBSERVE_ROOT_USER"]
    auth = base64.b64encode(f"{user}:{vault_secret('OPENOBSERVE_ROOT_PASSWORD')}".encode()).decode()
    return {
        "authorization": f"Basic {auth}",
        "organization": os.environ["OPENOBSERVE_ORG"],
        "stream-name": "default",
    }
