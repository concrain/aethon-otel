"""The live pair is the fixture: brain/lib/env.sh gives the host-side OPENOBSERVE_URL and
OTEL_EXPORTER_OTLP_ENDPOINT; the tests skip when OpenObserve does not answer /healthz."""

import os
import pathlib
import subprocess

import pytest
import requests

AETHON_ROOT = pathlib.Path(__file__).resolve().parents[5]
LIB = AETHON_ROOT / "infra/sidecar/otel/compose/scripts/lib.sh"


def pytest_configure(config):
    config.addinivalue_line(
        "markers",
        "integration: needs the observability pair up (tools/docker/stack.sh up observability)",
    )


def shell(script: str) -> str:
    """Run SCRIPT in bash after sourcing the OpenObserve lib (env.sh, the Vault bridge, the clock).

    The output is the value."""
    out = subprocess.run(
        ["bash", "-c", f'set +u; source "{LIB}"; set -u; {script}'],
        capture_output=True,
        text=True,
        timeout=60,
        env={**os.environ, "BRAIN_ROOT": str(AETHON_ROOT / "brain")},
    )
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip() or script)
    return out.stdout


@pytest.fixture(scope="session", autouse=True)
def pair_up():
    for var in (
        "OPENOBSERVE_URL",
        "OTEL_EXPORTER_OTLP_ENDPOINT",
        "OPENOBSERVE_ROOT_USER",
        "OO_ORG",
    ):
        os.environ[var] = shell(f'printf %s "${var}"').strip()
    try:
        r = requests.get(f"{os.environ['OPENOBSERVE_URL']}/healthz", timeout=3)
        r.raise_for_status()
    except Exception as e:  # noqa: BLE001 — the skip reason is the evidence
        pytest.skip(f"OpenObserve not answering at {os.environ['OPENOBSERVE_URL']}/healthz: {e}")
