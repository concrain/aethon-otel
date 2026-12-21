"""End to end against the live pair (observability-module/v2): a span exported through init_tracer
with OpenObserve's headers is found in OpenObserve by its trace id, carrying service.name."""

import base64
import json
import os
import time

import pytest
from opentelemetry import trace as otel_trace
from opentelemetry.sdk.trace import TracerProvider

from aethon.otel import SCHEMA_VERSION
from aethon.otel._trace import init_tracer

from .conftest import shell

pytestmark = pytest.mark.integration
SERVICE = "otel-e2e-test"


def _headers() -> dict[str, str]:
    """The exporter's headers, the password read from Vault here and nowhere else."""
    user = os.environ["OPENOBSERVE_ROOT_USER"]
    password = shell("vault_get_secret secret/data/shared OPENOBSERVE_ROOT_PASSWORD").strip()
    auth = base64.b64encode(f"{user}:{password}".encode()).decode()
    return {
        "authorization": f"Basic {auth}",
        "organization": os.environ["OO_ORG"],
        "stream-name": "default",
    }


def _trace_rows(trace_id: str, tries: int = 12, pause: float = 2.5) -> list[dict]:
    sql = (
        f"SELECT trace_id, service_name, operation_name FROM default WHERE trace_id = '{trace_id}'"
    )
    for _ in range(tries):
        rows = json.loads(shell(f"oo_sql {json.dumps(sql)}"))
        if rows:
            return rows
        time.sleep(pause)
    return []


def test_schema_version_is_the_contract():
    assert SCHEMA_VERSION == "observability-module/v2"


def test_span_reaches_openobserve_by_trace_id():
    init_tracer(SERVICE, headers=_headers())
    tracer = otel_trace.get_tracer(SERVICE)
    with tracer.start_as_current_span("e2e-root") as root:
        with tracer.start_as_current_span("e2e-child"):
            trace_id = format(root.get_span_context().trace_id, "032x")
    provider = otel_trace.get_tracer_provider()
    assert isinstance(provider, TracerProvider)
    provider.force_flush(timeout_millis=5000)

    rows = _trace_rows(trace_id)
    assert rows, f"trace {trace_id} not in OpenObserve at {os.environ['OPENOBSERVE_URL']}"
    assert {r["service_name"] for r in rows} == {SERVICE}
    assert {"e2e-root", "e2e-child"} <= {r["operation_name"] for r in rows}
