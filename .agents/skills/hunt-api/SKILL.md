---
name: hunt-api
description: "Săn lỗ hổng API (REST/GraphQL/gRPC): BOLA/IDOR, BFLA, mass assignment, JWT/OAuth, batching & rate-limit."
---

# /hunt-api — API Attack Surface Hunting (Authorized RoE)

> **RoE Gate**: Kiểm tra `.agents/state/RoE.md` (`/roe`) & tài khoản test riêng (`Account A`/`B`) trước khi gửi request. Kết quả gắn `Observed`/`Inferred` và chuyển `../bb-triage-validator/SKILL.md` (7-Question Gate) trước khi báo cáo.

## 1. Attack Surface & Enumeration
- **Signals**: `/api/`, `/v1/`, `/graphql`, `/rest/`, gRPC (`application/grpc`, HTTP/2), `/swagger`, `/api-docs`, `/openapi.json`.
- **Enumerate**: Parse Swagger/OpenAPI; GraphQL introspection (`__schema`); gRPC server reflection (`grpcurl -plaintext <host> list`). Nếu thiếu spec: `ffuf -w <api-wordlist> -u https://HOST/FUZZ` + `httpx` (tôn trọng rate limit RoE).

## 2. Hunt Checklist (OWASP API Top 10)
1. **BOLA / IDOR (API #1)**: Đổi ID đối tượng (số, UUID, path/body/header) giữa Account A và Account B (`Body-Diff`).
2. **BFLA**: Gọi endpoint admin/privileged bằng user thường; đổi HTTP method (`GET` -> `PUT`/`DELETE`); thử undocumented endpoints trong OpenAPI/JS bundle.
3. **Mass Assignment**: Chèn thêm field nhạy cảm (`role`, `isAdmin`, `verified`, `balance`, `tenantId`) vào JSON body và quan sát thay đổi state.
4. **Excessive Data Exposure**: So raw JSON response với dữ liệu hiển thị trên UI (token, PII, trường nội bộ/tenant khác).
5. **Auth & Token**: JWT (`alg:none`, weak secret, `kid` injection, thiếu check `aud`/`exp`), API-key reuse, missing auth trên route phụ, OAuth `scope`/`redirect_uri`.
6. **GraphQL & gRPC**: GraphQL batching/aliases (bypass rate-limit OTP/login), nested depth DoS, field suggestion; gRPC reflection + tamper protobuf fields.
7. **Rate Limit / Pagination**: Unbounded pagination (`limit=99999`), thiếu throttle ở OTP/login/coupon.

## 3. Triage & Output
- **Severity**: `CRITICAL` (unauth admin/cross-tenant); `HIGH` (BOLA/BFLA/privesc); `MEDIUM` (excessive data/rate-limit gap).
- Với phát hiện có HTTP request/response xác nhận -> redact token/PII qua `../bb-triage-validator/SKILL.md` -> viết report qua `../bb-report-writer/SKILL.md`.
