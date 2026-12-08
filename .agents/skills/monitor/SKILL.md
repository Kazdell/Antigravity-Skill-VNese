---
name: monitor
description: "Observability: structured JSON logs, trace ID, PII mask, Sentry, /health. T: monitor, log."
---

# /monitor — Observability, Structured Logging & Health Probes

*(Note: Swarm stall monitoring uses `swarm_monitor`, not this skill.)*

## 1. Structured JSON Logging & Trace Propagation
- Use native structured loggers (`tracing` Rust, `ILogger<T>`/`Serilog` .NET, `slog`/`zap` Go, `SLF4J` Java, `structlog` Python, `pino` Node). NEVER use `println!`, `Console.WriteLine`, `System.out.println`, `fmt.Println`, or `console.log` in business code.
- Emit parameterized key-value fields (`timestamp`, `level`, `service`, `correlation_id`/`trace_id`, `duration_ms`): `INFO` business milestones | `WARN` recoverable anomalies | `ERROR` failures w/ stack & context | `DEBUG` diagnostics.
- Propagate `correlation_id` / `trace_id` via Core middleware (MDC / Tracing Span / Activity / `context.Context` / OpenTelemetry) across outbound HTTP/RPC calls; reuse existing Core request-logging filters.

## 2. Mandatory PII & Secret Masking
- **NEVER log plaintext**: `password`, `token`, `secret`, `apiKey`, `otp`, `pin`, card numbers, national IDs, auth headers.
- Register new sensitive domain fields in the project's `sensitive-fields` / serializer redaction config.

## 3. Error Tracking, Health Probes & Alerts
- Wire stack error tracking (Sentry / OpenTelemetry / Datadog) with release & environment tags.
- Expose `/health` (fast liveness, no external deps) and `/ready` (checks critical DB/Cache with short timeout `<= 2s`).
- Define alert SLOs: 5xx error rate, p95/p99 latency, queue depth, CPU/memory/DB pool saturation.
