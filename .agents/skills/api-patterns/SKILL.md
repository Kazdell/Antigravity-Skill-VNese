---
name: api-patterns
description: "REST/GraphQL/RPC API design (URI, status, paging, errors, cURL). T: thiết kế API, endpoint, REST, GraphQL."
---

# /api-patterns — REST, GraphQL & RPC Design Standards

## 1. REST URI, Verbs & Compatibility
- Plural lowercase `kebab-case` nouns: `GET/POST /api/v1/{resources}` (list/search `200`, create `201`), `GET/PUT/PATCH/DELETE /api/v1/{resources}/{id}` (`200`/`204`).
- Versioning via URL `/api/v1/...`; when renaming published routes, keep backward-compatible route alias for existing clients.
- Use `Idempotency-Key` header on retriable mutations (`POST` payments/orders).

## 2. Boundary Validation, Paging & Responses
- Validate input ONCE at API boundary (DTO/Validator/Schema); NEVER accept raw DB Entities from clients.
- Pagination: cursor-based for feeds/large tables, offset/page (`PagedData<T>`) for admin grids; always whitelist sort fields and cap `pageSize`.
- Standardize response envelope (`BaseResponse<T>`, `PagedData<T>`) and map Domain Errors consistently in Global Error Handler (RFC 7807 Problem Details or project standard):
  - `400` validation/domain rule | `401` unauthenticated | `403` forbidden | `404` missing | `409` duplicate/optimistic-lock conflict | `422` unprocessable | `429` rate limit.

## 3. GraphQL Standards
- Schema-first, domain-oriented types (not DB table mirrors); use Connections (`edges`/`pageInfo`) for lists; explicit nullable vs non-nullable fields.
- Prevent N+1 via **DataLoader** batching; enforce query depth, complexity cost limits, and persisted queries in prod.

## 4. API Test Artifact Rule
- When user requests API tests (`cho api test`), output a complete Markdown Artifact with ready-to-run **Bruno** (`.bru` request files / `bru run` CLI) and `cURL` payloads for all business cases + auth header instructions (`Authorization: Bearer <TOKEN>` / Gateway headers).
