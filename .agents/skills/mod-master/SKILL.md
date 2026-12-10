---
name: mod-master
description: "[fast|full] Pipeline mod offline: new-mod.ps1 Fast-Track hoặc 5 pha /mod-*. T: làm mod trọn gói, mod game."
---

# /mod-master — Unified End-to-End Game Modding Pipeline (Fast-Track + 5-Phase)

Đường ống điều phối khép kín từ **đường dẫn game / ý tưởng mod thô** tới **bản mod chạy ổn định, đúng offset 100% và không tụt FPS**, hỗ trợ **Template-First Fast-Track** (1 lệnh dựng khung từ `D:\Modding\templates\`) hoặc đầy đủ 5 pha kèm `/goal` / Native Swarm.

> **Sub-Skills được điều phối**: [`/mod-plan`](../mod-plan/SKILL.md) ➔ [`/mod-dump`](../mod-dump/SKILL.md) ➔ [`/mod-create`](../mod-create/SKILL.md) ➔ [`/mod-test`](../mod-test/SKILL.md) ➔ [`/mod-debug`](../mod-debug/SKILL.md)
> **Playbooks cốt lõi**: [`AC_Bypass_Strategy`](../AC_Bypass_Strategy/SKILL.md) | [`Reverse_Engineering_Offsets`](../Reverse_Engineering_Offsets/SKILL.md) | [`Code_Injection_Internal_Modding`](../Code_Injection_Internal_Modding/SKILL.md) | [`Game_Engine_Math_Overlay`](../Game_Engine_Math_Overlay/SKILL.md) | [`Project_Architecture_Scaffold`](../Project_Architecture_Scaffold/SKILL.md)

---

## ⚡ FAST-TRACK MODE (Template-First Cho Game Offline Quen Thuộc)

Khi làm mod **Single-player / Offline** có Engine phổ biến (Unity Mono/IL2CPP, Unreal, Godot, Native C++, Electron/RPGMaker, Java, hoặc Save Editor):
1. **Nhận diện Engine trong 1 bước** (`mod-plan §1`) → xác nhận không phải game online có AC.
2. **Dựng khung trong 1 lệnh** vào `D:\Modding\mods\<GameName>\`:
   ```powershell
   D:\Modding\templates\new-mod.ps1 -Name "<GameName>" -Engine "<engine/variant>" -Exe "<Game.exe>"
   ```
   *(Chạy `-List` để xem danh mục: `unity/mono-bepinex`, `unity/il2cpp-native`, `unreal/ue4ss-lua`, `godot/pck-patch`, `native/external-cpp`, `native/internal-cpp`, `web-electron/js-asar-patch`, `java/javassist-patch`, `save-editor/universal-py`).*
3. **Đi thẳng vào chế tạo:**
   - **Track C / Save Editor**: Unpack/patch trực tiếp bằng script sinh sẵn (`repatch.ps1` / `unpack_repack.ps1` / `save_editor.py`).
   - **Track A / B (cần offset)**: Dump + chạy ngay `src\Probe\phase0_probe.cpp` đã sinh sẵn để khóa offset `Observed`, rồi code tính năng luôn vào `src\Mod\`.

---

## CÁC LUẬT BẤT DI BẤT DỊCH (NON-NEGOTIABLE GUARDRAILS)

1. **Strict State Machine (Cấm Nhảy Cóc)**: Bắt buộc đi đúng thứ tự **Pha 1 → Pha 2 → Pha 3 → Pha 4 (⇄ Pha 5)**. Không được viết code Mod chính ở Pha 3 trước khi hoàn tất Pha 2.
2. **Zero-Drift 3-Layer Offset Gate**:
   - **Layer 1**: Ưu tiên **Resolve-Once at Init** (`il2cpp_class_get_field_from_name`, `UE4SS FindProperty`, startup AOB) hoặc trích xuất trực tiếp từ Dumper / **`Zword MCP`** (`compact_evidence: true`, `Observed`). Cấm tính nhẩm struct padding bằng mắt.
   - **Layer 2**: Khóa mọi struct bằng `static_assert(offsetof(...))` (C++) / `const_assert!` (Rust) và ghi vào `docs/offsets/OFFSETS_DICTIONARY.md`.
   - **Layer 3 (Gate B)**: Với Track A/B dùng memory offset, bắt buộc chạy **Phase-0 Read-Only Live Probe** (`src\Probe\phase0_probe.cpp`) đọc giá trị thật từ RAM game đang chạy và xác nhận khớp 100% với User trước khi sang Pha 3.
3. **Performance-First Budget**:
   - **Zero Lookup in Hot Paths**: Cấm reflection, `FindObject`, `GetFullName()`, `il2cpp_resolve_icall`, hay heap allocation trong `Update()`, `Tick()`, `ProcessEvent`, `hkPresent`.
   - **Batch-Read & Thread Pacing**: External (Track A) phải batch-read nguyên block struct 1 lần `RPM`, tách Slow/Fast thread có `sleep_for`, bật VSync & foreground-only render.
   - **Minimal Footprint**: Với Single-player/Offline, ưu tiên **Track C (Source Patch)** → **Minimal Native DLL** / **Light Harmony/UE4SS** (không kéo framework nặng nếu chỉ làm trainer nhẹ).
4. **2 Chốt Duyệt Gọn (Approval Gates)**:
   - **Gate A (Cuối Pha 1)**: Trình bày ngắn gọn `Engine + Track + Performance Budget + Plan` chờ User duyệt *(tự động bỏ qua nếu User ghi `[auto]`)*.
   - **Gate B (Cuối Pha 2 — Track A/B)**: Trình bày kết quả **Phase-0 Live Probe** (giá trị đọc từ RAM thật) chờ User xác nhận khớp game đang mở *(bỏ qua cho Track C Source Patch & Save Editor)*.

---

## PHA 1: Recon, Community Intel & Kiến Trúc (`../mod-plan/SKILL.md`)

1. **Định danh Engine & Anti-Cheat**: Quét thư mục game (không quét mù thư mục lớn) xác định Engine (Unity IL2CPP/Mono, UE4/5, Godot, Java, Electron/Ren'Py, Native C++) và AC binary/driver.
2. **Lightweight Community Recon (`search_web` + Anti-Hype/Anti-Pasta Gate)**: Chạy 1 lượt tìm kiếm nhanh xem game có mã hóa metadata/GNames hay cơ chế đặc thù nào không. Áp dụng [`AC_Bypass_Strategy §5`](../AC_Bypass_Strategy/SKILL.md) (lọc theo độ mới, chống tin đồn hype, gắn nhãn **`Inferred`**).
3. **Chốt Track + Performance Budget + Swarm Tier**:
   - Nếu mục tiêu là game online có AC → dừng nhánh sinh code mod, chuyển sang chế độ **Defensive/Educational Architecture Analysis** (`AC_Bypass_Strategy/references/modern-ac-architecture-2026.md`).
   - Với game Offline/Single-player: chọn **Track (C / A / B hoặc Save Editor)** + Engine Template phù hợp trong `D:\Modding\templates\` qua ToT 3 trục (*Performance*, *Complexity*, *Maintenance*).
   - Xuất `docs/PLAN-{GameName}.md` gồm: **Performance Budget**, **Obligation Checklist** (mốc bám đích cho `/goal`), và **Dispatch Tier**:
     - `Tier 0` (`<= 5` files / patch đơn giản): Direct Scalpel (1 agent chạy thẳng).
     - `Tier 2` (`> 5` files / RE đa tầng + Core + UI): Kích hoạt **Native Swarm**.
4. **⛔ GATE A**: Chờ User xác nhận Plan & đường dẫn lưu project (trừ khi User truyền `[auto]`).

---

## PHA 2: Dump, Offset Contract Lock & Phase-0 Live Probe (`../mod-dump/SKILL.md`)

1. **Trích xuất SDK / Source / Zword Static RE**:
   - Chạy đúng Dumper cục bộ (`D:\Modding\Tool\`) hoặc gọi **`Zword MCP`** (`find_string`, `find_function`, `decompile` + `compact_evidence: true`, `read_class`). Dùng lại dump cũ nếu đúng phiên bản game.
   - Nếu là **Track C (Source Patch)** không dùng memory offset → chuyển thẳng sang **Pha 3**.
2. **Khóa Boundary Contract (`OFFSETS_DICTIONARY.md` + `offsets.hpp/.rs`)**:
   - Đối chiếu **Engine ABI Cheat Sheet** ([`Reverse_Engineering_Offsets §0`](../Reverse_Engineering_Offsets/SKILL.md)) để không thiếu `+0x10` (`Il2CppObject`), `+0x20` (`Il2CppArray`), `TArray`, `vtable*`, hay nhầm RVA/File Offset.
   - Ghi bảng `OFFSETS_DICTIONARY.md` và tạo header `offsets.hpp`/`offsets.rs` kèm `static_assert(offsetof(...))`.
3. **Chạy Phase-0 Read-Only Live Probe**:
   - Biên dịch nhanh CLI probe tối giản (`src\Probe\phase0_probe.cpp`, ~30 dòng) hoặc dùng `x64dbg`/`ReClass.NET` đọc Read-Only vào PID game đang mở, in giá trị thực (HP, Gold, Tọa độ...) + 64B hex dump lân cận.
4. **⛔ GATE B**: Đối chiếu kết quả Probe với User. Nếu giá trị lệch → quay lại Bước 1–2 ngay lập tức (tuyệt đối không sang Pha 3 khi offset chưa `Observed`).

---

## PHA 3: Hiện Thực Hóa & Điều Phối Native Swarm (`../mod-create/SKILL.md`)

1. **Khởi tạo khung chuẩn**: Chạy `D:\Modding\templates\new-mod.ps1` (hoặc theo [`Project_Architecture_Scaffold`](../Project_Architecture_Scaffold/SKILL.md)) để dựng thư mục trong `D:\Modding\mods\<GameName>\`.
2. **Thực thi theo Dispatch Tier**:
   - **Tier 0 (`<= 5` files / Single-track gọn)**: Thực hiện trực tiếp trong 1 luồng theo đúng Track (`C/A/B`) và Performance Checklist; **CẤM** gọi Subagent hay Swarm.
   - **Tier 2 (`> 5` files / RE đa tầng hoặc Core + Hook + UI song song)**: Nạp Global `/orchestrate` (`../orchestrate/SKILL.md`) + `C:\Users\ACER\.gemini\antigravity\builtin\skills\native_swarm\SKILL.md` và **TRỰC TIẾP gọi `swarm` tool** (`title`, `add`, `post_message`, `swarm_wait` — **CẤM tự hạ cấp xuống `invoke_subagent`**) với Contract-First Brief:

| Roster Worker | Workspace | Quyền Sở Hữu File & Nhiệm Vụ |
| :--- | :--- | :--- |
| `re-scout` | `inherit` | RE tĩnh/động bổ sung (Zword MCP / Dumper), cập nhật `OFFSETS_DICTIONARY.md` (Boundary Contract). |
| `mod-core` | `share` | Sở hữu `src/Trainer/core/` — Init resolver, AOB scanner, hooks/memory batch-reader theo Contract. |
| `mod-ui` | `share` | Sở hữu `src/Trainer/ui/` — ImGui/egui overlay, hotkeys, fast-exit render loop (không chạm `core/`). |
| `offset-verifier` | `inherit` | Thẩm định chéo từng byte `static_assert`, ABI alignment, null/page safety và Performance Guardrails (`0` lookup trong hot paths); ping thẳng `@mod-core` / `@mod-ui` qua `#seq`. |
| `monitor` | `inherit` | Load `swarm_monitor` tự động canh kẹt ngầm. |

3. **Land & Single Scoped Build**: Nếu chạy Swarm trên `workspace: "share"`, gộp sạch thay đổi đã được `offset-verifier` duyệt về nhánh chính rồi chạy **1 lệnh build xác minh** (`cmake --build` / `cargo check` / `javac`).

---

## PHA 4: Kiểm Chứng Hiệu Năng, Ổn Định & Cô Lập (`../mod-test/SKILL.md`)

1. **Compile & Static Assert Audit**: Xác nhận build sạch (`0` lỗi, toàn bộ `static_assert` PASS).
2. **Kiểm chứng Offline Modding**:
   - Chạy **Functional Toggle** + **Performance Profiling** (đo FPS & 1% low trước/sau bật mod, CPU usage `< 1–2%`) + **Stability Stress Test** (chuyển màn, load save, Alt+Tab, eject sạch).

---

## PHA 5: Vòng Lặp Tự Phục Hồi (`/goal` Loop) & Bàn Giao (`../mod-debug/SKILL.md`)

- **Autonomous `/goal` Persistence**: Khi chạy kèm `/goal`, theo dõi sát **Obligation Checklist** đã cam kết ở Pha 1.
  - Nếu gặp **lỗi build, crash `0xC0000005`, lệch offset, hoặc tụt FPS** ở Pha 4 → **KHÔNG DỪNG NỬA CHỪNG**: tự động chuyển sang [`/mod-debug`](../mod-debug/SKILL.md) (CoT + Offset-Drift Checklist + Performance Regression Audit), sửa dứt điểm nguyên nhân gốc và quay lại Pha 4 đến khi đạt **100% PASS**.
- **Đóng phiên & Bàn giao**:
  - Đóng sạch mọi phiên Frida / debugger / binary session nếu có mở.
  - Cập nhật trạng thái cuối vào `docs/PLAN-{GameName}.md` và `docs/offsets/OFFSETS_DICTIONARY.md`.
  - Xuất báo cáo tóm tắt ngắn gọn (3–5 ý: Track đã chọn, danh sách Offset `Observed`, kết quả Build/FPS, link file) hoặc chạy `/handover` nếu phiên dài.
