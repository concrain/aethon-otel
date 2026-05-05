"""
Integration test fixtures.

All integration tests require Loki and Tempo running locally.
Start them with:
    docker compose -f tests/integration/docker-compose.integration.yml up -d

Skip automatically when services are not reachable.
"""

import pytest
import requests as _requests

LOKI_URL = "http://localhost:3100"
TEMPO_URL = "http://localhost:3200"


def pytest_configure(config):
    config.addinivalue_line(
        "markers",
        "integration: requires Loki + Tempo — run docker compose up first",
    )


@pytest.fixture(scope="session", autouse=True)
def require_observability_stack():
    """Skip all tests in this package if Loki or Tempo are not reachable."""
    try:
        r = _requests.get(f"{LOKI_URL}/ready", timeout=3)
        if "ready" not in r.text:
            raise RuntimeError(f"Loki not ready: {r.text}")
    except Exception:
        pytest.skip("Loki not reachable at localhost:3100 — run docker compose up first")

    try:
        r = _requests.get(f"{TEMPO_URL}/ready", timeout=3)
        if "ready" not in r.text:
            raise RuntimeError(f"Tempo not ready: {r.text}")
    except Exception:
        pytest.skip("Tempo not reachable at localhost:3200 — run docker compose up first")
