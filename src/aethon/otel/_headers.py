"""The three OpenObserve headers a service sends with its OTLP export: the root user and the organization from the environment (canonical identifiers), the password from Vault at the call."""

from __future__ import annotations

import base64
import os

from aethon.vault import vault_secret


def openobserve_headers() -> dict[str, str]:
    user = os.environ["OPENOBSERVE_ROOT_USER"]
    auth = base64.b64encode(f"{user}:{vault_secret('OPENOBSERVE_ROOT_PASSWORD')}".encode()).decode()
    return {
        "authorization": f"Basic {auth}",
        "organization": os.environ["OPENOBSERVE_ORG"],
        "stream-name": "default",
    }
