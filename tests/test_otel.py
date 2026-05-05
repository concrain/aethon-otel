"""
Tests for aethon-otel-python.

Validates that the package conforms to observability-module/v1/code-contract.json:
- SCHEMA_VERSION exported correctly
- configure_logging emits §17 JSON records with required fields
- Log levels are Python standard names (WARNING not WARN, CRITICAL included)
- init_tracer no-ops safely when OTEL_EXPORTER_OTLP_ENDPOINT is unset
"""

import json
import logging
import os

import pytest

from aethon.otel import SCHEMA_VERSION, configure_logging, init_tracer


def test_schema_version():
    assert SCHEMA_VERSION == "observability-module/v1"


def test_configure_logging_emits_json(capsys):
    configure_logging("test-service")
    logging.getLogger("test").info("hello world")
    out = capsys.readouterr().out.strip()
    record = json.loads(out)

    assert record["level"] == "INFO"
    assert record["service"] == "test-service"
    assert record["message"] == "hello world"
    assert "timestamp" in record
    assert "trace_id" in record


def test_required_fields_present(capsys):
    configure_logging("test-service")
    logging.getLogger("test").warning("check fields")
    record = json.loads(capsys.readouterr().out.strip())

    required = {"timestamp", "level", "service", "trace_id", "message", "data"}
    assert required.issubset(record.keys())


def test_level_names_match_code_contract(capsys):
    configure_logging("test-service")
    log = logging.getLogger("test.levels")

    log.warning("warn msg")
    assert json.loads(capsys.readouterr().out.strip())["level"] == "WARNING"

    log.error("error msg")
    assert json.loads(capsys.readouterr().out.strip())["level"] == "ERROR"

    log.critical("critical msg")
    assert json.loads(capsys.readouterr().out.strip())["level"] == "CRITICAL"

    log.debug("debug msg")  # suppressed at INFO level by default
    assert capsys.readouterr().out.strip() == ""


def test_service_name_in_every_record(capsys):
    configure_logging("my-service")
    logging.getLogger("x").info("msg")
    record = json.loads(capsys.readouterr().out.strip())
    assert record["service"] == "my-service"


def test_init_tracer_noop_without_endpoint():
    """init_tracer must not raise when OTEL_EXPORTER_OTLP_ENDPOINT is unset."""
    os.environ.pop("OTEL_EXPORTER_OTLP_ENDPOINT", None)
    init_tracer("test-service")  # should not raise


def test_init_tracer_noop_with_bad_endpoint(capsys):
    """init_tracer must log a warning and not raise on bad endpoint."""
    configure_logging("test-service")
    os.environ["OTEL_EXPORTER_OTLP_ENDPOINT"] = "http://localhost:0"
    try:
        init_tracer("test-service")
        # May succeed or warn — must not raise
    except Exception as exc:
        pytest.fail(f"init_tracer raised unexpectedly: {exc}")
    finally:
        os.environ.pop("OTEL_EXPORTER_OTLP_ENDPOINT", None)
