# Changelog

All notable changes to aethon-otel-python will be documented in this file.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
This project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.0.1] — 2026-05-06

### Fixed
- Bridge Python logging to OTel LoggerProvider so log records flow through
  both the 17 JSON stdout handler and the OTLP export pipeline
- Add `extend_path` to `aethon` namespace `__init__.py` for proper namespace
  package resolution

## [2.0.0] — 2026-05-05

### Added
- Unified `init_telemetry()` entry point configuring all three OTel signals
  (traces, logs, metrics) in one call
- `shutdown_telemetry()` with `atexit` registration for graceful provider flush
- `story_id_ctx` ContextVar for automatic story-ID injection into log records
- OTLP metric export via `MeterProvider` + `PeriodicExportingMetricReader`
- OTLP log export via `LoggerProvider` + `BatchLogRecordProcessor`
- Idempotency guard: double `init_telemetry()` raises `RuntimeError`

### Changed
- **Breaking:** replaced single-signal `init_tracer()` public API with
  three-signal `init_telemetry()` — callers must update import and call site

### Migration from v1.x

```python
# Before (v1.x):
from aethon.otel import init_tracer
init_tracer("my-service")

# After (v2.x):
from aethon.otel import init_telemetry
init_telemetry("my-service")
# Now also configures log export + metric export automatically.
# shutdown_telemetry() is registered via atexit — no manual cleanup needed.
```

## [1.0.1] — 2026-04-28

### Added
- Initial release — single-signal tracer init (`init_tracer`)
- 17 structured JSON logging handler (`_JsonFormatter`, `_OTelLogFilter`)
- OTLP span export via `TracerProvider` + `BatchSpanProcessor`
- `SCHEMA_VERSION` constant (`otel-module/v1`)
