---
name: nodejs-backend
description: "Node.js/TS backend (Express/Fastify, layered DI, Prisma, Zod, event-loop). T: code Node, Express, Fastify, API Node."
---

# /nodejs-backend — Production Node.js & TypeScript Backend

## 1. Architecture & Layering
- **Flow**: `Routes -> Controllers -> Services -> Repositories -> DB` (zero layer skipping; collapse only for tiny CRUD scripts).
- **Framework**: Prefer **Fastify** (schema-first, high throughput) or **Express** (existing ecosystem); target **ESM** + Node 22+ (`node:test`, native `fetch`, `--experimental-strip-types` when appropriate).
- **Routes**: Zero business logic; bind middleware, schema validation, and async error wrapper (`asyncErrorWrapper` or Fastify native async).
- **Controllers**: Parse validated input -> invoke Service -> return standardized response (`BaseResponse<T>` / `PagedData<T>`). NEVER call ORM/Prisma directly.
- **Services**: Framework-agnostic business logic; constructor DI for Repositories/Ports; pure & unit-testable.
- **Repositories**: Encapsulate Prisma/SQL queries, explicit `select`/projections (no raw entity leaks), transactions (`$transaction`), intent-named methods.

## 2. Boundary, Config & Error Discipline
- **Config**: Parse & validate env vars ONCE at startup (`zod` -> `config.ts`); NEVER read raw runtime env directly inside business modules.
- **Validation**: Validate `body`/`query`/`params`/webhooks ONCE at API boundary (Zod/TypeBox); trust typed DTOs inside Services.
- **Errors**: Typed `AppError(statusCode, code, message, isOperational)` hierarchy + 1 centralized error middleware. Map operational errors -> structured JSON; log unexpected errors via structured logger/Sentry (`pino`/Sentry). NEVER `console.log` or empty `catch`.

## 3. Event Loop, Async & Concurrency
- **Non-Blocking**: NEVER run sync I/O (`*Sync`), heavy regex (ReDoS), or CPU loops on the main event loop -> offload to `worker_threads` or streams (`pipeline`).
- **Backpressure & Timeouts**: Bound parallel promises (`p-limit` / chunking); set `AbortController` / `AbortSignal.timeout()` on outbound HTTP & DB calls.
- **Graceful Shutdown**: Handle `SIGTERM`/`SIGINT` -> stop accepting requests -> drain in-flight requests -> close DB/Redis pools -> exit with timeout guard.

## 4. Security & Data Access
- Enforce Helmet headers, strict CORS allowlist, per-route rate limiting, Argon2id/Bcrypt password hashing, constant-time token comparison (`crypto.timingSafeEqual`).
- Prevent N+1 queries (batch `IN`/joins/`include` with `select`); enforce soft-delete filters (`deletedAt: null`) consistently.

## 5. Verification Gate
- Scoped check at service root only (1x at end): typecheck (`tsc --noEmit`) + scoped test (`vitest run <file>` or `node --test <file>`).
