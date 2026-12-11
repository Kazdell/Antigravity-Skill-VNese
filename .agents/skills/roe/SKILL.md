---
name: roe
description: "Khởi tạo Rules of Engagement (.agents/state/RoE.md) xác nhận phạm vi hợp pháp cho RE/Modding/Security test."
---

# /roe — Authorized Security & Bug Bounty Rules of Engagement (RoE)

Khởi tạo hồ sơ xác nhận phạm vi hợp pháp tại `.agents/state/RoE.md` trước khi tiến hành khảo sát, phân tích dịch ngược ứng dụng hoặc kiểm thử bảo mật được ủy quyền.

## Quy Trình Thực Hiện Khi Gọi `/roe [Target] [Mode]`

1. **Xác định tham số đầu vào**:
   - **Target**: Tên chương trình, domain/API, ứng dụng web/mobile/desktop hoặc binary mục tiêu.
   - **Mode**: Chọn 1 trong 3 chế độ:
     - `Bug Bounty`: Chương trình hợp pháp trên HackerOne, Bugcrowd, Intigriti, Immunefi, hoặc VDP công khai.
     - `WAPT / Audit`: Kiểm thử xâm nhập / kiểm toán bảo mật ứng dụng theo Statement of Work (SoW) hoặc hệ thống do tổ chức/người dùng sở hữu.
     - `Security RE`: Phân tích dịch ngược tĩnh/động binary, mobile app, Electron hoặc gói tin mạng trong phạm vi ủy quyền.
     - `Own Build / Lab / CTF`: Ứng dụng tự sở hữu, bài lab/CTF, hoặc phân tích dữ liệu tĩnh phòng thủ (`Static Data Analysis`).
   - Nếu người dùng chưa cung cấp In-Scope / Out-of-Scope, Program URL hoặc tài khoản test, hỏi ngắn gọn 1 lần để điền chính xác.

2. **Ghi tệp `.agents/state/RoE.md`** trong workspace hiện tại (`<Workspace>/.agents/state/RoE.md`):

```markdown
# RULES OF ENGAGEMENT (RoE) — AUTHORIZED SECURITY SCOPE

> **CLASSIFICATION**: AUTHORIZED SECURITY ASSESSMENT / BUG BOUNTY / RE
> **STATUS**: ACTIVE
> **ENGAGEMENT MODE**: {Bug Bounty | WAPT / Audit | Security RE | Own Build / Lab / CTF | Static Data Analysis}

## 1. AUTHORIZATION & PROGRAM METADATA
- **Primary Target / Program**: {TARGET}
- **Authorization Source / Program URL**: {PROGRAM_URL_OR_SOW}
- **Safe Harbor**: {YES / PROGRAM_POLICY}
- **Rate Limit / Testing Window**: {RATE_LIMIT_OR_STAGING_WINDOW}

## 2. SCOPE BOUNDARIES
- **In-Scope Assets**:
  - {IN_SCOPE_ASSETS}
- **Out-of-Scope Exclusions**:
  - {OUT_OF_SCOPE_ASSETS_AND_EXCLUDED_CLASSES}

## 3. AUTHORIZED ACTIVITIES & GUARDRAILS
- Static & dynamic analysis, attack surface mapping, and minimal-impact PoC verification strictly within declared scope.
- Use dedicated researcher-owned test accounts (Account A & Account B) only; zero access to real user data.
- Strictly prohibited: out-of-scope testing, service disruption (DoS), persistence, post-exploitation, or data exfiltration.
```

3. **Xác nhận ngắn gọn**: Báo đã ghi nhận `.agents/state/RoE.md` và gợi ý bước tiếp theo phù hợp (`/reframe sec`, `/bb-master` / `/bb-recon` cho Bug Bounty & WAPT, hoặc `/static-binary-triage` / `reverse-engineer-anything` cho Security RE).
