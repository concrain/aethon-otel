#!/usr/bin/env python3
"""dashboards.py list | render TITLE | validate: the OpenObserve dashboards, one source: `aethon` (the system, 1000 ft) and `<service> overview` (100 ft) for every canonical otel_services entry; every board validates against sidecar/schemas/openobserve-dashboard/v5 before it is sent."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
CANONICAL = HERE.parents[5] / "brain/lib/canonical.yaml"
SCHEMA = HERE.parents[3] / "schemas/openobserve-dashboard/v5/schema.json"

CONFIG = {"show_legends": True, "legends_position": None, "unit": None, "unit_custom": None, "decimals": 2, "top_results_others": False, "axis_border_show": False, "axis_width": None, "label_option": {"position": None, "rotate": 0}, "show_symbol": False, "line_interpolation": "smooth", "legend_width": {"value": None, "unit": "px"}, "base_map": {"type": "osm"}, "map_type": {"type": "world"}, "map_view": {"zoom": 1, "lat": 0, "lng": 0}, "map_symbol_style": {"size": "by Value", "size_by_value": {"min": 1, "max": 100}, "size_fixed": 2}, "drilldown": [], "mark_line": [], "override_config": [], "connect_nulls": False, "no_value_replacement": "", "wrap_table_cells": False, "table_transpose": False, "table_dynamic_columns": False, "mappings": [], "color": {"mode": "palette-classic", "fixedColor": ["#53ca53"], "seriesBy": "last"}, "trellis": {"layout": None, "num_of_columns": 1, "group_by_y_axis": False}}
QUERY_CONFIG = {"promql_legend": "", "layer_type": "scatter", "weight_fixed": 1, "limit": 0, "min": 0, "max": 100, "time_shift": []}
FILTER = {"filterType": "group", "logicalOperator": "AND", "conditions": []}


def _field(alias: str, label: str) -> dict:
    return {"label": label, "alias": alias, "column": alias, "color": None}


def sql(i: int, pid: str, typ: str, title: str, query: str, stream_type: str, y: list[tuple[str, str]], breakdown: str | None = None, *, x: int, yy: int, w: int = 24, unit: str | None = None) -> dict:
    cfg = dict(CONFIG, unit=unit)
    fields = {"stream": "default", "stream_type": stream_type, "x": [_field("t", "time")], "y": [_field(a, l) for a, l in y], "z": [], "breakdown": [_field(breakdown, breakdown)] if breakdown else [], "filter": FILTER}
    return {"id": pid, "type": typ, "title": title, "description": "", "config": cfg, "queryType": "sql", "queries": [{"query": query, "customQuery": True, "vrlFunctionQuery": "", "fields": fields, "config": QUERY_CONFIG}], "layout": {"x": x, "y": yy, "w": w, "h": 8, "i": i}, "htmlContent": "", "markdownContent": ""}


def promql(i: int, pid: str, title: str, query: str, legend: str, *, x: int, yy: int, w: int = 16, unit: str | None = None) -> dict:
    cfg = dict(CONFIG, unit=unit)
    fields = {"stream": "", "stream_type": "metrics", "x": [], "y": [], "z": [], "breakdown": [], "filter": FILTER}
    return {"id": pid, "type": "line", "title": title, "description": "", "config": cfg, "queryType": "promql", "queries": [{"query": query, "customQuery": True, "vrlFunctionQuery": "", "fields": fields, "config": dict(QUERY_CONFIG, promql_legend=legend)}], "layout": {"x": x, "y": yy, "w": w, "h": 8, "i": i}, "htmlContent": "", "markdownContent": ""}


def board(title: str, description: str, panels: list[dict], *tabs: tuple[str, list[dict]]) -> dict:
    all_tabs = [{"tabId": "default", "name": "Default", "panels": panels}] + [{"tabId": name.lower(), "name": name, "panels": ps} for name, ps in tabs]
    return {"version": 5, "dashboardId": "", "title": title, "description": description, "role": "", "owner": "", "created": "2026-12-16T00:00:00Z", "tabs": all_tabs, "variables": {"list": [], "showDynamicFilters": True}, "defaultDatetimeDuration": {"type": "relative", "relativeTimePeriod": "1h", "startTime": None, "endTime": None}}


WORK = "operation_name != 'XREADGROUP'"


def system() -> dict:
    return board("aethon", "the system at 1000 ft: latency first, then errors, throughput, logs, usage per service; the Infrastructure tab: Redis, RabbitMQ, the containers, the host", [
        sql(0, "p99", "line", "P99 latency by service (ms)", f"SELECT histogram(_timestamp, '1m') AS t, service_name, approx_percentile_cont(duration, 0.99)/1000 AS p99_ms FROM default WHERE {WORK} GROUP BY t, service_name ORDER BY t", "traces", [("p99_ms", "p99 ms")], "service_name", x=0, yy=0, unit="ms"),
        sql(1, "errors", "bar", "error spans by service", "SELECT histogram(_timestamp, '5m') AS t, service_name, count(*) AS errors FROM default WHERE span_status = 'ERROR' GROUP BY t, service_name ORDER BY t", "traces", [("errors", "errors")], "service_name", x=24, yy=0),
        sql(2, "rate", "line", "spans / min by service", f"SELECT histogram(_timestamp, '1m') AS t, service_name, count(*) AS spans FROM default WHERE {WORK} GROUP BY t, service_name ORDER BY t", "traces", [("spans", "spans")], "service_name", x=0, yy=8),
        sql(3, "logs", "bar", "log lines by level", "SELECT histogram(_timestamp, '5m') AS t, severity, count(*) AS lines FROM default GROUP BY t, severity ORDER BY t", "logs", [("lines", "lines")], "severity", x=24, yy=8),
        promql(4, "cpu", "CPU by service (cores)", "sum by (service_name) (rate(process_runtime_cpython_cpu_time[5m]))", "{service_name}", x=0, yy=16),
        promql(5, "mem", "memory by service (rss)", "sum by (service_name) (process_runtime_cpython_memory{type='rss'})", "{service_name}", x=16, yy=16, unit="bytes"),
        promql(6, "net", "bytes over the wire (host, per direction)", "sum by (direction) (rate(system_network_io[5m]))", "{direction}", x=32, yy=16, unit="bytes"),
    ], ("Infrastructure", infra_panels()))


def service(name: str) -> dict:
    me = f"service_name = '{name}'"
    return board(f"{name} overview", f"{name} at 100 ft: latency, errors, throughput, its log errors, its usage", [
        sql(0, "p99", "line", "P99 / P99.9 latency (ms)", f"SELECT histogram(_timestamp, '1m') AS t, approx_percentile_cont(duration, 0.99)/1000 AS p99_ms, approx_percentile_cont(duration, 0.999)/1000 AS p999_ms FROM default WHERE {me} AND {WORK} GROUP BY t ORDER BY t", "traces", [("p99_ms", "p99 ms"), ("p999_ms", "p99.9 ms")], x=0, yy=0, unit="ms"),
        sql(1, "slowest", "bar", "slowest operations, P99 (ms)", f"SELECT operation_name AS t, approx_percentile_cont(duration, 0.99)/1000 AS p99_ms FROM default WHERE {me} AND {WORK} GROUP BY operation_name ORDER BY p99_ms DESC LIMIT 12", "traces", [("p99_ms", "p99 ms")], x=24, yy=0, unit="ms"),
        sql(2, "errors", "bar", "error spans / min", f"SELECT histogram(_timestamp, '1m') AS t, count(*) AS errors FROM default WHERE {me} AND span_status = 'ERROR' GROUP BY t ORDER BY t", "traces", [("errors", "errors")], x=0, yy=8),
        sql(3, "rate", "line", "spans / min", f"SELECT histogram(_timestamp, '1m') AS t, count(*) AS spans FROM default WHERE {me} AND {WORK} GROUP BY t ORDER BY t", "traces", [("spans", "spans")], x=24, yy=8),
        sql(4, "logerr", "bar", "log errors / 5 min", f"SELECT histogram(_timestamp, '5m') AS t, count(*) AS errors FROM default WHERE service_name = '{name}' AND severity = 'ERROR' GROUP BY t ORDER BY t", "logs", [("errors", "errors")], x=0, yy=16),
        promql(5, "cpu", "CPU (cores)", f"sum(rate(process_runtime_cpython_cpu_time{{service_name='{name}'}}[5m]))", "cpu", x=24, yy=16, w=12),
        promql(6, "mem", "memory (rss)", f"process_runtime_cpython_memory{{service_name='{name}', type='rss'}}", "rss", x=36, yy=16, w=12, unit="bytes"),
    ])


INFRA_PANELS = {  # kind → the panels one entry of that kind gets (its name is the service_name the collector stamps on it)
    "redis": lambda n: [("mem", "memory used", f"redis_memory_used{{service_name='{n}'}}", "bytes"), ("ops", "commands / s", f"rate(redis_commands_processed{{service_name='{n}'}}[5m])", None), ("clients", "clients", f"redis_clients_connected{{service_name='{n}'}}", None)],
    "rabbitmq": lambda n: [("depth", "messages by state", f"sum by (state) (rabbitmq_message_current{{service_name='{n}'}})", None), ("pub", "published / s", f"rate(rabbitmq_message_published{{service_name='{n}'}}[5m])", None), ("ack", "acknowledged / s", f"rate(rabbitmq_message_acknowledged{{service_name='{n}'}}[5m])", None)],
    "postgresql": lambda n: [("backends", "backends", f"postgresql_backends{{service_name='{n}'}}", None), ("commits", "commits / s", f"rate(postgresql_commits{{service_name='{n}'}}[5m])", None), ("size", "database size", f"postgresql_db_size{{service_name='{n}'}}", "bytes")],
    "docker": lambda n: [("cpu", "container CPU (%)", "container_cpu_utilization", None), ("mem", "container memory", "container_memory_usage_total", "bytes"), ("net", "container network rx bytes / s", "rate(container_network_io_usage_rx_bytes[5m])", "bytes")],
}
INFRA_LEGEND = {"redis": "{service_name}", "rabbitmq": "{state}", "postgresql": "{service_name}", "docker": "{container_name}"}


def infra() -> list[dict]:
    return list(yaml.safe_load(CANONICAL.read_text()).get("otel_infra", []))


def infra_panels() -> list[dict]:
    panels = []
    row = 0
    for e in infra():
        for col, (pid, title, query, unit) in enumerate(INFRA_PANELS[e["kind"]](e["name"])):
            panels.append(promql(len(panels), f"{e['name']}-{pid}", f"{e['name']}: {title}", query, INFRA_LEGEND[e["kind"]], x=col * 16, yy=row * 8, unit=unit))
        row += 1
    panels.append(promql(len(panels), "host-cpu", "host: CPU utilization", "avg by (state) (system_cpu_utilization)", "{state}", x=0, yy=row * 8))
    panels.append(promql(len(panels), "host-mem", "host: memory utilization", "avg by (state) (system_memory_utilization)", "{state}", x=16, yy=row * 8))
    panels.append(sql(len(panels), "ctr-logs", "bar", "container log lines with 'error' / 5 min", "SELECT histogram(_timestamp, '5m') AS t, container_id, count(*) AS lines FROM default WHERE service_name = 'containers' AND match_all('error') GROUP BY t, container_id ORDER BY t", "logs", [("lines", "lines")], "container_id", x=32, yy=row * 8, w=16))
    return panels


def services() -> list[str]:
    return list(yaml.safe_load(CANONICAL.read_text())["otel_services"])


def all_boards() -> dict[str, dict]:
    out = {"aethon": system()}
    for s in services():
        out[f"{s} overview"] = service(s)
    return out


def validate() -> list[str]:
    import jsonschema

    schema = json.loads(SCHEMA.read_text())
    errors = []
    for title, b in all_boards().items():
        for e in jsonschema.Draft202012Validator(schema).iter_errors(b):
            errors.append(f"{title}: {'/'.join(str(p) for p in e.absolute_path)}: {e.message[:120]}")
    return errors


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "list":
        print("\n".join(all_boards()))
    elif cmd == "render":
        print(json.dumps(all_boards()[sys.argv[2]]))
    elif cmd == "validate":
        errs = validate()
        print("\n".join(errs) or f"{len(all_boards())} dashboards valid")
        sys.exit(1 if errs else 0)
    else:
        sys.exit(__doc__)
