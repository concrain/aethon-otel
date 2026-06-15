# Graph Report - otel  (2026-06-15)

## Corpus Check
- 16 files · ~6,787 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 195 nodes · 264 edges · 28 communities (17 shown, 11 thin omitted)
- Extraction: 88% EXTRACTED · 12% INFERRED · 0% AMBIGUOUS · INFERRED: 33 edges (avg confidence: 0.8)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `34d527e3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- [[_COMMUNITY_Community 0|Community 0]]
- [[_COMMUNITY_Community 1|Community 1]]
- [[_COMMUNITY_Community 2|Community 2]]
- [[_COMMUNITY_Community 3|Community 3]]
- [[_COMMUNITY_Community 4|Community 4]]
- [[_COMMUNITY_Community 5|Community 5]]
- [[_COMMUNITY_Community 6|Community 6]]
- [[_COMMUNITY_Community 7|Community 7]]
- [[_COMMUNITY_Community 8|Community 8]]
- [[_COMMUNITY_Community 9|Community 9]]
- [[_COMMUNITY_Community 10|Community 10]]
- [[_COMMUNITY_Community 11|Community 11]]
- [[_COMMUNITY_Community 12|Community 12]]
- [[_COMMUNITY_Community 13|Community 13]]
- [[_COMMUNITY_Community 14|Community 14]]
- [[_COMMUNITY_Community 15|Community 15]]
- [[_COMMUNITY_Community 16|Community 16]]
- [[_COMMUNITY_Community 17|Community 17]]
- [[_COMMUNITY_Community 18|Community 18]]
- [[_COMMUNITY_Community 19|Community 19]]
- [[_COMMUNITY_Community 20|Community 20]]
- [[_COMMUNITY_Community 21|Community 21]]
- [[_COMMUNITY_Community 22|Community 22]]
- [[_COMMUNITY_Community 23|Community 23]]
- [[_COMMUNITY_Community 24|Community 24]]

## God Nodes (most connected - your core abstractions)
1. `init_telemetry()` - 27 edges
2. `aethon/infra/observability` - 11 edges
3. `aethon-otel-python` - 9 edges
4. `test_trace_id_correlation()` - 8 edges
5. `Adding a new service` - 8 edges
6. `test_tempo_receives_otel_trace()` - 7 edges
7. `shutdown_telemetry()` - 7 edges
8. `init_tracer()` - 7 edges
9. `_configure_logging()` - 7 edges
10. `_JsonFormatter` - 6 edges

## Surprising Connections (you probably didn't know these)
- `test_tempo_receives_otel_trace()` --calls--> `init_tracer()`  [INFERRED]
  tests/integration/test_e2e.py → /Users/concrain/aethon/infra/api/otel/contract/src/aethon/otel/_trace.py
- `test_trace_id_correlation()` --calls--> `init_tracer()`  [INFERRED]
  tests/integration/test_e2e.py → /Users/concrain/aethon/infra/api/otel/contract/src/aethon/otel/_trace.py
- `Configure traces, logs, and metrics. Call once at service startup.      - Traces` --rationale_for--> `init_telemetry()`  [EXTRACTED]
  src/aethon/otel/_init.py → /Users/concrain/aethon/infra/api/otel/contract/src/aethon/otel/_init.py
- `Injects trace_id, span_id, and story_id into every LogRecord.      trace_id + sp` --rationale_for--> `_OTelLogFilter`  [EXTRACTED]
  src/aethon/otel/_log.py → /Users/concrain/aethon/infra/api/otel/contract/src/aethon/otel/_log.py
- `Install §17 JSON handler on the root logger.      Called by init_telemetry(). No` --rationale_for--> `_configure_logging()`  [EXTRACTED]
  src/aethon/otel/_log.py → /Users/concrain/aethon/infra/api/otel/contract/src/aethon/otel/_log.py

## Communities (28 total, 11 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.11
Nodes (25): _force_flush_tracer(), _push_to_loki(), _query_loki(), _query_tempo(), End-to-end integration tests for aethon-otel-python.  Validates the observabilit, Sanity: SCHEMA_VERSION matches code-contract id., All 5 §17 log levels can be pushed to Loki and queried back with required fields, OTel spans emitted via init_tracer reach Tempo and are queryable by trace_id. (+17 more)

### Community 1 - "Community 1"
Cohesion: 0.09
Nodes (21): §17 JSON log format, aethon/infra/observability, code:bash (# 1. Include in your docker-compose.yml), code:promql (histogram_quantile(0.999,), code:promql (sum(rate(traces_span_metrics_duration_milliseconds_count{), code:json ({), code:mermaid (flowchart LR), code:block14 (webhook-receiver                    RabbitMQ                ) (+13 more)

### Community 2 - "Community 2"
Cohesion: 0.13
Nodes (15): 1. Install the library, 2. Initialize telemetry (one call), 3. Create spans (standard OTel API), 4. Cross-service trace propagation (RabbitMQ), 5. Add to docker-compose, 6. Add to `.env`, 7. Create dashboard, Adding a new service (+7 more)

### Community 3 - "Community 3"
Cohesion: 0.21
Nodes (9): _configure_logging(), _JsonFormatter, _OTelLogFilter, §17 structured JSON logging handler.  Emits newline-delimited JSON to stdout. Ev, Formats every LogRecord as a single-line §17 JSON object., Injects trace_id, span_id, and story_id into every LogRecord.      trace_id + sp, Injects trace_id, span_id, and story_id into every LogRecord.      trace_id + sp, Install §17 JSON handler on the root logger.      Called by init_telemetry(). No (+1 more)

### Community 4 - "Community 4"
Cohesion: 0.14
Nodes (12): aethon-otel-python, code:toml (# pyproject.toml), code:python (from aethon.otel import init_telemetry, shutdown_telemetry), code:json ({), code:mermaid (flowchart LR), Configuration, How it works, Install (+4 more)

### Community 5 - "Community 5"
Cohesion: 0.15
Nodes (11): [1.0.1] — 2026-04-28, [2.0.0] — 2026-05-05, [2.0.1] — 2026-05-06, Added, Added, Added, Changed, Changelog (+3 more)

### Community 6 - "Community 6"
Cohesion: 0.22
Nodes (8): init_telemetry(), aethon-otel-python — unified telemetry init.  Implements: otel-module/v1 ADR: AD, Configure traces, logs, and metrics. Call once at service startup.      - Traces, Configure traces, logs, and metrics. Call once at service startup.      - Traces, _OTelLogFilter sets story_id to None when story_id_ctx.get() raises., init_telemetry() sets TracerProvider, LoggerProvider, MeterProvider., test_init_telemetry_configures_all_signals(), test_otel_log_filter_handles_story_id_failure()

### Community 7 - "Community 7"
Cohesion: 0.2
Nodes (9): Tests for aethon-otel-python.  Validates all three signals (traces, logs, metric, Log records include trace_id + span_id when inside an active span., MeterProvider is configured with OTLP exporter when endpoint is set., LogRecord with a 'data' attribute dict merges into the output data field., init_telemetry() clears pre-existing root logger handlers., test_handler_clearing(), test_log_record_has_trace_id_and_span_id(), test_log_record_includes_data_dict() (+1 more)

### Community 8 - "Community 8"
Cohesion: 0.22
Nodes (8): story_id is None when ContextVar is not set., Reset init state and env before each test., _shutdown_logger() logs warning on exception, does not raise., SCHEMA_VERSION matches otel-module/v1 contract., _reset_telemetry(), test_log_record_story_id_none_by_default(), test_schema_version(), test_shutdown_logger_handles_exception()

### Community 9 - "Community 9"
Cohesion: 0.5
Nodes (6): Graceful shutdown — flush + shutdown all OTel providers.  Calls force_flush(time, Flush and shut down all OTel providers.      Safe to call multiple times (provid, _shutdown_logger(), _shutdown_meter(), shutdown_telemetry(), _shutdown_tracer()

### Community 10 - "Community 10"
Cohesion: 0.25
Nodes (7): aethon/infra/observability/integration-tests, code:mermaid (graph LR), code:bash (# Start the observability stack), Configuration, Quick start, Test suites, What breaks without this

### Community 11 - "Community 11"
Cohesion: 0.33
Nodes (5): _init_metrics(), OTLP metric export — MeterProvider + PeriodicExportingMetricReader.  Reads OTEL_, Configure the global OTel MeterProvider.      Called by init_telemetry(). Not pa, _init_metrics() returns None and logs warning on setup failure., test_metric_setup_failure_returns_none()

### Community 12 - "Community 12"
Cohesion: 0.33
Nodes (5): _init_log_export(), OTLP log export — LoggerProvider + BatchLogRecordProcessor.  Sends structured lo, Configure the global OTel LoggerProvider for OTLP export.      Called by init_te, _init_log_export() returns None and logs warning on setup failure., test_log_export_setup_failure_returns_none()

### Community 13 - "Community 13"
Cohesion: 0.4
Nodes (3): Integration test fixtures.  All integration tests require Loki and Tempo running, Skip all tests in this package if Loki or Tempo are not reachable., require_observability_stack()

## Knowledge Gaps
- **88 isolated node(s):** `Reset init state and env before each test.`, `SCHEMA_VERSION matches otel-module/v1 contract.`, `init_telemetry() sets TracerProvider, LoggerProvider, MeterProvider.`, `init_telemetry() still configures §17 logging even without endpoint.`, `Double init_telemetry() raises RuntimeError (idempotency guard).` (+83 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `init_telemetry()` connect `Community 6` to `Community 0`, `Community 3`, `Community 7`, `Community 8`, `Community 11`, `Community 12`, `Community 14`, `Community 15`, `Community 16`, `Community 17`, `Community 18`, `Community 19`, `Community 20`, `Community 21`, `Community 22`, `Community 23`, `Community 24`?**
  _High betweenness centrality (0.210) - this node is a cross-community bridge._
- **Why does `init_tracer()` connect `Community 0` to `Community 6`?**
  _High betweenness centrality (0.117) - this node is a cross-community bridge._
- **Why does `_configure_logging()` connect `Community 3` to `Community 6`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Are the 23 inferred relationships involving `init_telemetry()` (e.g. with `test_init_telemetry_configures_all_signals()` and `test_init_telemetry_noop_without_endpoint()`) actually correct?**
  _`init_telemetry()` has 23 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Reset init state and env before each test.`, `SCHEMA_VERSION matches otel-module/v1 contract.`, `init_telemetry() sets TracerProvider, LoggerProvider, MeterProvider.` to the rest of the system?**
  _88 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.11 - nodes in this community are weakly interconnected._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.09 - nodes in this community are weakly interconnected._