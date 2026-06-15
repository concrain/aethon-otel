# Graph Report - contract  (2026-06-15)

## Corpus Check
- 11 files · ~3,241 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 123 nodes · 183 edges · 21 communities (12 shown, 9 thin omitted)
- Extraction: 84% EXTRACTED · 16% INFERRED · 0% AMBIGUOUS · INFERRED: 30 edges (avg confidence: 0.8)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `dd7893f9`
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

## God Nodes (most connected - your core abstractions)
1. `init_telemetry()` - 27 edges
2. `aethon-otel-python` - 9 edges
3. `shutdown_telemetry()` - 7 edges
4. `_configure_logging()` - 7 edges
5. `_JsonFormatter` - 6 edges
6. `_OTelLogFilter` - 6 edges
7. `test_shutdown_telemetry_flushes_providers()` - 5 edges
8. `test_shutdown_tracer_handles_exception()` - 5 edges
9. `test_shutdown_logger_handles_exception()` - 5 edges
10. `test_shutdown_meter_handles_exception()` - 5 edges

## Surprising Connections (you probably didn't know these)
- `Configure traces, logs, and metrics. Call once at service startup.      - Traces` --rationale_for--> `init_telemetry()`  [EXTRACTED]
  src/aethon/otel/_init.py → /Users/concrain/aethon/infra/api/otel/contract/src/aethon/otel/_init.py
- `Injects trace_id, span_id, and story_id into every LogRecord.      trace_id + sp` --rationale_for--> `_OTelLogFilter`  [EXTRACTED]
  src/aethon/otel/_log.py → /Users/concrain/aethon/infra/api/otel/contract/src/aethon/otel/_log.py
- `Install §17 JSON handler on the root logger.      Called by init_telemetry(). No` --rationale_for--> `_configure_logging()`  [EXTRACTED]
  src/aethon/otel/_log.py → /Users/concrain/aethon/infra/api/otel/contract/src/aethon/otel/_log.py
- `test_init_telemetry_configures_all_signals()` --calls--> `init_telemetry()`  [INFERRED]
  /Users/concrain/aethon/infra/api/otel/contract/tests/test_otel.py → /Users/concrain/aethon/infra/api/otel/contract/src/aethon/otel/_init.py
- `test_init_telemetry_noop_without_endpoint()` --calls--> `init_telemetry()`  [INFERRED]
  /Users/concrain/aethon/infra/api/otel/contract/tests/test_otel.py → /Users/concrain/aethon/infra/api/otel/contract/src/aethon/otel/_init.py

## Communities (21 total, 9 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.18
Nodes (14): Graceful shutdown — flush + shutdown all OTel providers.  Calls force_flush(time, Flush and shut down all OTel providers.      Safe to call multiple times (provid, _shutdown_logger(), _shutdown_meter(), shutdown_telemetry(), _shutdown_tracer(), shutdown_telemetry() calls force_flush + shutdown on all providers., _shutdown_tracer() logs warning on exception, does not raise. (+6 more)

### Community 1 - "Community 1"
Cohesion: 0.21
Nodes (9): _configure_logging(), _JsonFormatter, _OTelLogFilter, §17 structured JSON logging handler.  Emits newline-delimited JSON to stdout. Ev, Formats every LogRecord as a single-line §17 JSON object., Injects trace_id, span_id, and story_id into every LogRecord.      trace_id + sp, Injects trace_id, span_id, and story_id into every LogRecord.      trace_id + sp, Install §17 JSON handler on the root logger.      Called by init_telemetry(). No (+1 more)

### Community 2 - "Community 2"
Cohesion: 0.14
Nodes (12): aethon-otel-python, code:toml (# pyproject.toml), code:python (from aethon.otel import init_telemetry, shutdown_telemetry), code:json ({), code:mermaid (flowchart LR), Configuration, How it works, Install (+4 more)

### Community 3 - "Community 3"
Cohesion: 0.15
Nodes (11): [1.0.1] — 2026-04-28, [2.0.0] — 2026-05-05, [2.0.1] — 2026-05-06, Added, Added, Added, Changed, Changelog (+3 more)

### Community 4 - "Community 4"
Cohesion: 0.22
Nodes (8): init_telemetry(), aethon-otel-python — unified telemetry init.  Implements: otel-module/v1 ADR: AD, Configure traces, logs, and metrics. Call once at service startup.      - Traces, Configure traces, logs, and metrics. Call once at service startup.      - Traces, MeterProvider is configured with OTLP exporter when endpoint is set., LogRecord with a 'data' attribute dict merges into the output data field., test_log_record_includes_data_dict(), test_metric_provider_configured()

### Community 5 - "Community 5"
Cohesion: 0.25
Nodes (7): Tests for aethon-otel-python.  Validates all three signals (traces, logs, metric, story_id is None when ContextVar is not set., Reset init state and env before each test., _OTelLogFilter sets trace_id/span_id to None when OTel span lookup fails., _reset_telemetry(), test_log_record_story_id_none_by_default(), test_otel_log_filter_handles_import_failure()

### Community 6 - "Community 6"
Cohesion: 0.33
Nodes (5): _init_log_export(), OTLP log export — LoggerProvider + BatchLogRecordProcessor.  Sends structured lo, Configure the global OTel LoggerProvider for OTLP export.      Called by init_te, _init_log_export() returns None and logs warning on setup failure., test_log_export_setup_failure_returns_none()

### Community 7 - "Community 7"
Cohesion: 0.33
Nodes (5): init_tracer(), OTel tracer provider init.  Reads OTEL_EXPORTER_OTLP_ENDPOINT from the environme, Configure the global OTel tracer provider.      Reads OTEL_EXPORTER_OTLP_ENDPOIN, init_tracer() logs warning on setup failure, does not raise., test_trace_setup_failure_logs_warning()

### Community 8 - "Community 8"
Cohesion: 0.29
Nodes (6): story_id_ctx ContextVar propagates to log records., _OTelLogFilter sets story_id to None when story_id_ctx.get() raises., SCHEMA_VERSION matches otel-module/v1 contract., test_log_record_has_story_id_from_contextvar(), test_otel_log_filter_handles_story_id_failure(), test_schema_version()

### Community 9 - "Community 9"
Cohesion: 0.33
Nodes (5): _init_metrics(), OTLP metric export — MeterProvider + PeriodicExportingMetricReader.  Reads OTEL_, Configure the global OTel MeterProvider.      Called by init_telemetry(). Not pa, _init_metrics() returns None and logs warning on setup failure., test_metric_setup_failure_returns_none()

## Knowledge Gaps
- **49 isolated node(s):** `Reset init state and env before each test.`, `SCHEMA_VERSION matches otel-module/v1 contract.`, `init_telemetry() sets TracerProvider, LoggerProvider, MeterProvider.`, `init_telemetry() still configures §17 logging even without endpoint.`, `Double init_telemetry() raises RuntimeError (idempotency guard).` (+44 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `init_telemetry()` connect `Community 4` to `Community 0`, `Community 1`, `Community 5`, `Community 6`, `Community 7`, `Community 8`, `Community 9`, `Community 10`, `Community 11`, `Community 12`, `Community 13`, `Community 14`, `Community 15`, `Community 16`, `Community 17`, `Community 18`?**
  _High betweenness centrality (0.349) - this node is a cross-community bridge._
- **Why does `_configure_logging()` connect `Community 1` to `Community 4`?**
  _High betweenness centrality (0.144) - this node is a cross-community bridge._
- **Why does `init_tracer()` connect `Community 7` to `Community 4`?**
  _High betweenness centrality (0.055) - this node is a cross-community bridge._
- **Are the 23 inferred relationships involving `init_telemetry()` (e.g. with `test_init_telemetry_configures_all_signals()` and `test_init_telemetry_noop_without_endpoint()`) actually correct?**
  _`init_telemetry()` has 23 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Reset init state and env before each test.`, `SCHEMA_VERSION matches otel-module/v1 contract.`, `init_telemetry() sets TracerProvider, LoggerProvider, MeterProvider.` to the rest of the system?**
  _49 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Community 2` be split into smaller, more focused modules?**
  _Cohesion score 0.14 - nodes in this community are weakly interconnected._