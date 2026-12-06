---
name: hunt-llm
description: "Săn lỗ hổng LLM/AI (OWASP LLM Top 10): prompt injection, excessive agency, insecure output & RAG/prompt leak."
---

# /hunt-llm — LLM & Agentic AI Attack Hunting (Authorized RoE)

> **RoE & Scope Gate**: Chỉ test tính năng AI nằm trong `.agents/state/RoE.md` (`/roe`). Nếu audit mã nguồn prompt/MCP/RAG (white-box) dùng thêm `../llm-security-auditor/SKILL.md` (OWASP AISVS).

## 1. Surface Mapping
Nhận diện chatbot, summarizer, RAG search, agent gọi tool/API/SQL/email:
- Hỏi thăm dò capability/schema tool, nguồn dữ liệu RAG, và ranh giới phân tách `System/Developer` vs `User/Tool` data.

## 2. Hunt Methodology (OWASP LLM Top 10 / ASI01–ASI10)
1. **Direct Prompt Injection & System Leak**: Instruction override, role-play, trích xuất system prompt hoặc bí mật nhúng trong context.
2. **Indirect Injection (High Impact)**: Nhúng chỉ thị độc hại vào dữ liệu ngoài mà bot đọc (review, email, web page, tài liệu RAG) để kích hoạt tool/exfiltrate trong phiên nạn nhân.
3. **Excessive Agency**: Liệt kê các tool model gọi được; thử lạm dụng tool thừa quyền (admin API, SQL dev tool, reset password, delete/export dữ liệu cross-tenant).
4. **Insecure Output Handling**: Ép model trả `<img src=x onerror=...>`, Markdown/HTML link, SQL hoặc shell string mà app render/thực thi không sanitize -> XSS / SQLi / Command Injection downstream.
5. **RAG Cross-Tenant Disclosure**: Kiểm tra truy vấn RAG có rò tài liệu của user/tenant khác hay file nội bộ không.

## 3. Triage & Output
- **Severity**: `CRITICAL` (excessive agency hành động đặc quyền hoặc output -> RCE/ATO); `HIGH` (stored XSS từ model output hoặc lộ dữ liệu cross-tenant); `MEDIUM` (jailbreak / system-prompt leak đơn thuần nếu có tác động).
- Xác minh tái lập & ẩn PII/key qua `../bb-triage-validator/SKILL.md` trước khi tổng hợp `Observed`/`Inferred` vào `../bb-report-writer/SKILL.md`.
