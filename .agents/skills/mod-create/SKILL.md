---
name: mod-create
description: >-
  Hiện thực hóa mã nguồn Mod/Trainer theo đúng Track đã chốt: Track A (External
  Rust/C++ Overlay), Track B (Internal DLL MinHook/DX ImGui), Track C (Source
  Patch Godot/Mono/Java) và Track D (Kernel/BYOVD).
---

# /mod-create — Performance-First & Track-Driven Mod Implementation

> **Skill Navigation**: [`/mod-master`](../mod-master/SKILL.md) | [`/mod-plan`](../mod-plan/SKILL.md) ➔ [`/mod-dump`](../mod-dump/SKILL.md) ➔ `/mod-create` ➔ [`/mod-test`](../mod-test/SKILL.md) ➔ [`/mod-debug`](../mod-debug/SKILL.md) ➔ [`/handover`](../handover/SKILL.md)

## CRITICAL RULES
1. **Pre-Condition Hard Gate**: Đối với Track A/B/D dùng memory offset, **CẤM** viết code chức năng/UI chính nếu `OFFSETS_DICTIONARY.md` còn offset ở trạng thái `Inferred`/`Unknown`, thiếu `static_assert(offsetof(...))`, hoặc chưa qua **Gate B (Phase-0 Live Probe)**.
2. **Track-Driven & Performance-First**: Đi đúng Track (**A / B / C / D**) và **Performance Budget** đã chốt ở `/mod-plan`:
   - **Zero Lookup in Hot Paths**: Cấm gọi reflection/lookup/string allocation trong `Update()`, `Tick()`, `ProcessEvent`, `hkPresent` (phải **Resolve-Once at Init**).
   - **Batch-Read & Thread Pacing**: External phải batch-read nguyên block struct 1 lần `RPM` và tách thread có `sleep_for` (cấm spin-loop).
3. **Defensive Memory Safety**: Luôn kiểm tra con trỏ `!= 0`, `VirtualQueryEx` (External) hoặc pointer sanity check (Internal) để chống `0xC0000005`.
4. **Project Structure & Swarm Ownership**: Khởi tạo khung project (`Project_Architecture_Scaffold`) trước khi nạp thư viện ngoài. Nếu `> 5` files / đa tầng, tách **Native Swarm** (`workspace: "share"` cho Authors):
   - `src/Shared/offsets.hpp` (Contract đã khóa ở `/mod-dump` — Read-Only).
   - `mod-core` sở hữu `src/Trainer/core/` (memory, hooks, init resolver).
   - `mod-ui` sở hữu `src/Trainer/ui/` (ImGui/egui overlay, hotkeys, menu).
   - `offset-verifier` (`workspace: "inherit"`) thẩm định `static_assert`, alignment và Performance Guardrails.

---

## Hướng Thực Thi Theo Từng Track

### TRACK A — External (Out-of-Process `.exe`)
- **Đọc trước khi code**: [`Game_Engine_Math_Overlay/SKILL.md`](../Game_Engine_Math_Overlay/SKILL.md) (Batch-Read, Thread Pacing, W2S) và [`AC_Bypass_Strategy/SKILL.md`](../AC_Bypass_Strategy/SKILL.md) (nếu cần stealth L2–L5).
- **Toolchain**: Rust (`windows`, `eframe/egui`) hoặc C++ (`GLFW + OpenGL3 + Dear ImGui`).
- **Quy chuẩn**: Mở `OpenProcess` quyền tối thiểu (`PROCESS_VM_READ` nếu chỉ đọc — cấm `PROCESS_ALL_ACCESS`), validate `VirtualQueryEx`, **Batch-Read struct**, tách Slow Poller (5–15Hz) / Fast ESP (60–120Hz), bật VSync & foreground-only rendering.

### TRACK B — Internal DLL (In-Process `.dll`)
- **Đọc trước khi code**: [`Code_Injection_Internal_Modding/SKILL.md`](../Code_Injection_Internal_Modding/SKILL.md) và [`AC_Bypass_Strategy/SKILL.md`](../AC_Bypass_Strategy/SKILL.md) (nếu có AC).
- **Toolchain**: C++ SHARED library (`MinHook` + optional `ImGui DX11/DX12`) hoặc Framework nhẹ (`BepInEx`/`Harmony`, `UE4SS`) nếu ưu tiên zero-offset cho single-player.
- **Quy chuẩn**: Resolve & cache toàn bộ class/field/`UFunction*` **1 lần lúc Init**; O(1) pointer filter trong `ProcessEvent`; fast-exit trong `hkPresent` khi menu tắt + hook `ResizeBuffers` chống crash Alt+Tab; `DllMain` không block loader lock; khôi phục quyền trang nhớ (tránh `PAGE_EXECUTE_READWRITE`).

### TRACK C — Source Patch (Ưu tiên An toàn & Hiệu năng Tốt Nhất)
- **Godot**: Sửa trực tiếp file `.gd` trích xuất từ `.pck`, đặt cạnh `.exe` để game tự ưu tiên nạp (`0` runtime injection overhead).
- **Unity Mono**: Sửa IL qua `dnSpy` hoặc viết Harmony prefix/postfix sạch không reflection per-frame.
- **Java**: Đọc [`Java_Swing_Javassist_Modding/SKILL.md`](../Java_Swing_Javassist_Modding/SKILL.md), vá bytecode bằng `Javassist` rồi đóng gói lại `jar uf`.
- **Electron / Ren'Py / RPG Maker**: Patch trực tiếp script `.js`/`.rpy` và đóng gói lại `.asar`/thư mục game.

### TRACK D — Kernel Driver (`.sys`)
- **Đọc trước khi code**: [`AC_Bypass_Strategy/SKILL.md`](../AC_Bypass_Strategy/SKILL.md) (§3 L6 HVCI/Blocklist Reality Check).
- **Toolchain**: C++ WDK (`ntoskrnl.lib`), xác minh `KeGetCurrentIrql() == PASSIVE_LEVEL`, kiểm tra `_EPROCESS` liveness trước khi đọc/ghi để tránh BSOD; chỉ thử nghiệm trong VM cô lập.
