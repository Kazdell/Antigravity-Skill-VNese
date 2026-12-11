---
name: roe
description: "Khởi tạo Rules of Engagement (.agents/state/RoE.md) xác nhận phạm vi hợp pháp cho RE/Modding/Security test."
---

# /roe — Game Modding & Local RE Scope Initialization

Khởi tạo hồ sơ xác nhận phạm vi hợp lệ tại `.agents/state/RoE.md` trước khi tiến hành phân tích dịch ngược tĩnh/động hoặc phát triển mod trên game/ứng dụng mục tiêu.

## Quy Trình Thực Hiện Khi Gọi `/roe [Target]`

1. **Xác nhận tham số đầu vào**:
   - **Target**: Tên game / engine / đường dẫn bản dựng cục bộ hoặc mẫu dữ liệu tĩnh cần phân tích.
   - **Environment**: `Single-Player / Offline`, `Private Dedicated Server`, `Own Build / Local Lab / CTF`, hoặc `Static Data Analysis (Defensive/Research)`.
   - **Anti-Cheat Status**: Không có AC, User-mode AC, hoặc Kernel AC (ghi rõ chính sách kiểm thử cô lập trên VM / bản offline).

2. **Ghi tệp `.agents/state/RoE.md`** trong workspace hiện tại (`<Workspace>/.agents/state/RoE.md`):

```markdown
# RULES OF ENGAGEMENT (RoE) — LOCAL RE & GAME MODDING SCOPE

> **CLASSIFICATION**: LOCAL REVERSE ENGINEERING / GAME MODDING / LAB
> **STATUS**: ACTIVE
> **ENGAGEMENT MODE**: {RE / Modding | Own Build / Lab / CTF | Static Data Analysis}

## 1. TARGET & ENVIRONMENT METADATA
- **Target Game / Binary / Sample**: {TARGET}
- **Engine / Version**: {ENGINE_AND_BUILD_VERSION}
- **Environment**: {SINGLE_PLAYER_OFFLINE | PRIVATE_SERVER | OWN_BUILD_LAB_CTF | STATIC_DATA_ANALYSIS}
- **Authorization / Ownership**: Local legitimately owned copy / self-owned build / authorized research lab

## 2. SCOPE BOUNDARIES
- **In-Scope Files / Modules**:
  - {IN_SCOPE_BINARIES_AND_SAVE_DIRS}
- **Out-of-Scope Exclusions**:
  - Public competitive multiplayer servers, other players' accounts, unauthorized third-party commercial services

## 3. SAFETY GUARDRAILS
- Static-first analysis; always back up game saves and original binaries before patching.
- Verify all offsets via Phase-0 Read-Only Probe (Zword MCP / CLI) before writing memory or installing hooks.
- Close all debugger/Frida/Zword sessions cleanly after verification.
```

3. **Xác nhận ngắn gọn**: Báo đã ghi nhận `.agents/state/RoE.md` và gợi ý bước tiếp theo phù hợp (`/reframe sec`, `/mod-plan`, `/mod-master`, hoặc `/static-binary-triage`).
