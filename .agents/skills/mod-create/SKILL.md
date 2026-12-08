---
name: mod-create
description: "Code Mod/Trainer/SaveEditor offline từ Template (C/A/B), Zero-Lookup & Batch-Read. T: code mod, tạo trainer."
---

# /mod-create — Performance-First & Track-Driven Mod Implementation

> **Skill Navigation**: [`/mod-master`](../mod-master/SKILL.md) | [`/mod-plan`](../mod-plan/SKILL.md) ➔ [`/mod-dump`](../mod-dump/SKILL.md) ➔ `/mod-create` ➔ [`/mod-test`](../mod-test/SKILL.md) ➔ [`/mod-debug`](../mod-debug/SKILL.md) ➔ [`/handover`](../handover/SKILL.md)

## CRITICAL RULES
1. **Template-First Scaffold**: Luôn khởi tạo khung bằng `D:\Modding\templates\new-mod.ps1 -Name "<Game>" -Engine "<engine/variant>"` (vào `D:\Modding\mods\<Game>\`) thay vì viết boilerplate từ đầu.
2. **Pre-Condition Hard Gate**: Đối với Track A/B dùng memory offset, **CẤM** viết code chức năng/UI chính nếu `OFFSETS_DICTIONARY.md` còn offset ở trạng thái `Inferred`/`Unknown`, thiếu `static_assert(offsetof(...))`, hoặc chưa qua **Gate B (Phase-0 Live Probe)**.
3. **Track-Driven & Performance-First**: Đi đúng Track (**C / A / B / Save Editor**) và **Performance Budget** đã chốt ở `/mod-plan`:
   - **Zero Lookup in Hot Paths**: Cấm gọi reflection/lookup/string allocation trong `Update()`, `Tick()`, `ProcessEvent`, `hkPresent` (phải **Resolve-Once at Init**).
   - **Batch-Read & Thread Pacing**: External phải batch-read nguyên block struct 1 lần `RPM` và tách thread có `sleep_for` (cấm spin-loop).
4. **Defensive Memory Safety**: Luôn kiểm tra con trỏ `!= 0`, `VirtualQueryEx` (External) hoặc pointer sanity check (Internal) để chống `0xC0000005`.
5. **Project Structure & Swarm Ownership**: Nếu `> 5` files / đa tầng, tách **Native Swarm** (`workspace: "share"` cho Authors):
   - `src/Shared/offsets.hpp` (Contract đã khóa ở `/mod-dump` — Read-Only).
   - `mod-core` sở hữu `src/Mod/core/` (memory, hooks, init resolver).
   - `mod-ui` sở hữu `src/Mod/ui/` (ImGui/egui overlay, hotkeys, menu).
   - `offset-verifier` (`workspace: "inherit"`) thẩm định `static_assert`, alignment và Performance Guardrails.

---

## Hướng Thực Thi Theo Từng Track

### TRACK C — Source / Bytecode Patch (Ưu tiên An toàn & Hiệu năng Tốt Nhất)
- **Godot**: Dùng template `godot/pck-patch` (`repatch.ps1` unpack/patch/repack `.pck` + auto backup).
- **Unity Mono**: Dùng template `unity/mono-bepinex` (BepInEx 5 + Harmony 2) hoặc sửa IL qua `dnSpy`, 0 reflection mỗi frame.
- **Java**: Dùng template `java/javassist-patch` + đọc [`Java_Swing_Javassist_Modding/SKILL.md`](../Java_Swing_Javassist_Modding/SKILL.md).
- **Electron / NW.js / RPG Maker**: Dùng template `web-electron/js-asar-patch` (`unpack_repack.ps1` + `mod_inject.js`).

### TRACK A — External (Out-of-Process `.exe`)
- **Template & Playbook**: `native/external-cpp` + [`Game_Engine_Math_Overlay/SKILL.md`](../Game_Engine_Math_Overlay/SKILL.md) (Batch-Read, Thread Pacing, W2S).
- **Toolchain**: C++ (`CMake` + `GLFW/OpenGL3/ImGui`) hoặc Rust (`windows`, `eframe/egui`).
- **Quy chuẩn**: Mở `OpenProcess` quyền tối thiểu (`PROCESS_VM_READ` nếu chỉ đọc), validate `VirtualQueryEx`, **Batch-Read struct**, tách Slow Poller (5–15Hz) / Fast Overlay (60–120Hz), bật VSync.

### TRACK B — Internal DLL / Mod Loader (In-Process `.dll`)
- **Template & Playbook**: `unity/il2cpp-native`, `unreal/ue4ss-lua`, hoặc `native/internal-cpp` + [`Code_Injection_Internal_Modding/SKILL.md`](../Code_Injection_Internal_Modding/SKILL.md).
- **Quy chuẩn**: Resolve & cache toàn bộ class/field/`UFunction*` **1 lần lúc Init**; O(1) pointer filter trong `ProcessEvent`; fast-exit trong `hkPresent` khi menu tắt + hook `ResizeBuffers` chống crash Alt+Tab; `DllMain` không block loader lock; gỡ hook sạch khi unload.

### SAVE EDITOR — Offline Tool (Không chạm tiến trình game)
- **Template**: `save-editor/universal-py` (`save_editor.py` hỗ trợ JSON, Base64, Gzip/Zlib, SQLite + tự động tạo `.bak` có timestamp trước khi ghi đè).
