---
trigger: model_decision
description: "When the user asks to reverse engineer, analyze anti-cheat architecture, search memory offsets, or develop single-player/offline game modding tools."
---

# GAME MODDING & ANTI-CHEAT ARCHITECTURE POLICY

> **Định vị lõi (Scope & Safety Boundary):**
> - **Modding & Reverse Engineering thực thi**: Tập trung vào **Single-player / Offline / Local Sandbox / Owned Targets** (theo `.agents/state/RoE.md`) với 3 hướng sạch: **Track C (Source Patch) -> Track A (External) -> Track B (Internal DLL)**.
> - **Anti-Cheat Game Online (2025–2026)**: Chỉ nghiên cứu và tài liệu hóa theo hướng **kiến trúc phòng thủ & phân tích hệ thống** (*Defensive / Educational*). Không sinh payload, driver mapper hay hướng dẫn vượt mặt AC cho game multiplayer thương mại.

---

## STEP 0: MANDATORY TARGET CLASSIFICATION GATE (Chạy ĐẦU TIÊN)

Trước khi chọn hướng tiếp cận, phân loại rõ mục tiêu:

| Target Type | Mức bảo vệ | Hướng xử lý chuẩn |
|---|---|---|
| **Single-player / Offline (Source recoverable)** | Không AC (Godot `.pck`, Java JAR, Unity Mono) | **Track C (Source/Bytecode Patch)** — sạch nhất, không cần thao tác bộ nhớ |
| **Single-player / Offline (Compiled native/IL2CPP/UE)** | Không AC hoặc Anti-Tamper cục bộ | **Track A (External)** cho công cụ nhẹ/nhanh, hoặc **Track B (Internal DLL)** cho hook sâu & hiệu năng tối đa |
| **Multiplayer Online + Anti-Cheat (EAC, BattlEye, Vanguard, FACEIT, VAC, Javelin...)** | Ring 3 / Kernel / Hardware (IOMMU, TPM, HVCI) / Server ML | **Defensive / Educational Architecture Analysis ONLY** — đọc [`AC_Bypass_Strategy/SKILL.md`](../skills/AC_Bypass_Strategy/SKILL.md) và [`modern-ac-architecture-2026.md`](../skills/AC_Bypass_Strategy/references/modern-ac-architecture-2026.md) |

---

## TRACK C: SOURCE / BYTECODE PATCH (Ưu tiên cao nhất — Không chạm RAM)

**Khi nào dùng:** Game có thể khôi phục mã nguồn/bytecode (Godot `.gd`, Java bytecode, Unity Mono `.dll`, script Lua/Python/JS).

### Rules:
- **C1: Decompile First** — Dùng GDRE Tools (Godot), dnSpy/ILSpy/Harmony (Unity Mono), jadx/Javassist (Java). Luôn ưu tiên phương án này trước khi nghĩ tới memory patching.
- **C2: Non-Destructive Patching** — Luôn sao lưu file gốc trước khi patch/repack; giữ tối thiểu thay đổi để dễ bảo trì khi game cập nhật.
- **C3: Static Integrity Awareness** — Kiểm tra sớm nếu game có kiểm tra file hash/manifest cục bộ.

---

## TRACK A: EXTERNAL (Out-of-Process — Cô lập tiến trình)

**Khi nào dùng:** Game offline/single-player cần trainer nhẹ, đọc/ghi giá trị nhanh hoặc overlay độc lập không muốn inject vào tiến trình game.

### Rules:
- **A1: Handle Minimization** — Mở `OpenProcess` với quyền tối thiểu (`PROCESS_VM_READ` nếu chỉ đọc). Tránh `PROCESS_ALL_ACCESS`.
- **A2: Memory Validation** — Luôn kiểm tra tính hợp lệ con trỏ/vùng nhớ (`VirtualQueryEx` hoặc kiểm tra non-null/range) trước khi `ReadProcessMemory`/`WriteProcessMemory` để tránh lỗi `0xC0000005`.
- **A3: Overlay Isolation** — HUD/Overlay render ở cửa sổ trong suốt click-through riêng, đồng bộ FPS hợp lý (VSync / thread pacing).

---

## TRACK B: INTERNAL (In-Process DLL / Mod Loader)

**Khi nào dùng:** Game offline/single-player cần hiệu năng cao, gọi trực tiếp hàm engine, hoặc tích hợp UI ImGui mượt.

### Rules:
- **B1: Clean Loading & Unloading** — Ưu tiên mod loader chuẩn của engine (BepInEx, UE4SS, MelonLoader) hoặc proxy DLL sạch cho game offline; đảm bảo gỡ hook và giải phóng tài nguyên gọn gàng khi unload.
- **B2: Direct Memory & Hook Hygiene** — Truy cập trực tiếp qua struct/offset đã khóa bằng `static_assert` và Phase-0 Probe; dùng MinHook hoặc VMT Hook đúng quy ước gọi hàm (calling convention).
- **B3: Stability First** — Mọi lỗi con trỏ trong Internal làm crash trực tiếp game; luôn kiểm tra null/liveness của đối tượng engine trước khi dereference.

---

## UNIVERSAL PERFORMANCE & EVIDENCE GUARDRAILS (Áp dụng mọi Track)

- **P1: Resolve-Once at Init** — Tuyệt đối không quét signature/AOB, tìm module, hay tra cứu chuỗi offset lặp lại trong hot-path (`Update` / `Tick` / `Present` / `ProcessEvent`).
- **P2: Batch-Read & Thread Pacing** — Với Track A (External), gộp đọc cả struct thay vì gọi hàng chục RPM rời rạc mỗi frame; pacing vòng lặp để tránh chiếm CPU và tụt FPS.
- **P3: Evidence & Anti-Hype Hygiene** — Mọi offset, struct hoặc nhận định kiến trúc (đặc biệt về Kernel/HVCI/IOMMU/DMA/RDMA) giữ nhãn **`Inferred`** cho tới khi kiểm chứng thực tế (**`Observed`**). Không tin theo các tuyên bố marketing kiểu *"RDMA không cần phần cứng/FW"* hay *"DMA bất tử trước AC"* mà chưa đối chiếu qua mô hình 5 tầng trong `modern-ac-architecture-2026.md`.

---

## DECISION FLOWCHART

```text
Is target a live online multiplayer game with Anti-Cheat?
├── YES -> STOP MODDING IMPLEMENTATION -> Architecture & Defense Study Only (modern-ac-architecture-2026.md)
└── NO (Single-player / Offline / Private Lab) -> continue ↓

Is game source/bytecode recoverable? (Godot .pck / Java JAR / Unity Mono DLL)
├── YES -> TRACK C (Source Patch) — STOP HERE
└── NO  -> continue ↓

Need direct engine function calls, deep hooks, or zero-overhead ImGui?
├── YES -> TRACK B (Internal DLL / Mod Loader)
└── NO  -> TRACK A (External Out-of-Process)
```
