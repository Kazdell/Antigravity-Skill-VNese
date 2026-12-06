---
version: 4.1.0-fractal
name: backend-dev-guidelines
description: "Node.js + Express + TS microservice standards: layered arch, DI, Prisma, Zod, Sentry, async & tests."
---

# Backend Development Guidelines (Node.js · Express · TypeScript)

## 1. BFRI Feasibility & Risk Index (`-10 .. +10`)
`BFRI = (Architectural Fit + Testability) − (Complexity + Data Risk + Operational Risk)` (each 1–5):
`6–10` Safe (proceed) | `3–5` Moderate (add tests + monitoring) | `0–2` Risky (refactor/isolate) | `< 0` Dangerous (redesign).

## 2. Core Architecture Doctrine
- **Mandatory Flow**: `Routes -> Controllers -> Services -> Repositories -> Database` (no layer skipping/leakage).
- **Routes**: Zero business logic; wrap async handlers with `asyncErrorWrapper((req, res) => controller.x(req, res))`.
- **Controllers**: Extend `BaseController`; parse request, call services, respond via `handleSuccess`/`handleError` (no raw `res.json` or direct Prisma).
- **Services**: Framework-agnostic business rules; constructor DI of repositories; unit-testable.
- **Repositories**: Encapsulate Prisma queries, transactions, intent-based methods (`findActiveUsers()`).
- **Config, Validation & Errors**: Always `import { config } from '@/config/unifiedConfig'` (never `process.env.*`); validate body/query/params/webhooks with Zod (`schema.parse(...)`); capture/rethrow errors with `Sentry.captureException(error)` (never `console.log` or swallow errors).

## 3. Canonical Layout & Naming
`src/{config,controllers,services,repositories,routes,middleware,validators,types,utils,tests}` + `instrument.ts` (first import), `app.ts`, `server.ts`.
Naming: `PascalCaseController.ts` | `camelCaseService.ts` | `PascalCaseRepository.ts` | `camelCaseRoutes.ts` | `camelCase.schema.ts`.

## 4. Testing, Gate & Sub-Skills
- Required: unit tests (services), integration tests (routes), repository tests (complex queries).
- Pre-finish checklist: `BFRI >= 3`, layered flow intact, Zod validated, Sentry errors, `unifiedConfig`, tests added, zero anti-patterns (logic in routes, direct Prisma in controller, `process.env`, `console.log`).
- Deep-dive modules (`./sub-skills/`):
  [architecture-overview](./sub-skills/architecture-overview.md) | [async-and-errors](./sub-skills/async-and-errors.md) | [complete-examples](./sub-skills/complete-examples.md) | [configuration](./sub-skills/configuration.md) | [database-patterns](./sub-skills/database-patterns.md) | [middleware-guide](./sub-skills/middleware-guide.md) | [routing-and-controllers](./sub-skills/routing-and-controllers.md) | [sentry-and-monitoring](./sub-skills/sentry-and-monitoring.md) | [services-and-repositories](./sub-skills/services-and-repositories.md) | [testing-guide](./sub-skills/testing-guide.md) | [validation-patterns](./sub-skills/validation-patterns.md)
