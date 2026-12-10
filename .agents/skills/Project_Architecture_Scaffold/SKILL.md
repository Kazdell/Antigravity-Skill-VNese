---
name: Project_Architecture_Scaffold
description: "Cấu trúc D:\\Modding (mods/, templates/, new-mod.ps1) & khung dự án mod chuẩn. T: scaffold, cấu trúc mod."
---

# PROJECT ARCHITECTURE SCAFFOLD — Game Modding Standard

> **Khi nào load**: Khi khởi tạo dự án mod mới hoặc refactor project lộn xộn.
> **Chi tiết mẫu build & tài liệu**: [`references/scaffold-examples.md`](./references/scaffold-examples.md) | [`references/code-architecture.md`](./references/code-architecture.md) | [`references/doc-templates.md`](./references/doc-templates.md).

---

## 1. Cấu Trúc Workspace Root (`D:\Modding\`) & Khởi Tạo 1 Lệnh

```text
D:\Modding\
├── .agents\          ← Rules, skills & state
├── Tool\             ← Công cụ RE/Dump dùng chung (Unity, UE, Godot, Zword, Ghidra GUI, x64dbg)
├── templates\        ← Kho template phân chia theo Engine + script new-mod.ps1
│   ├── _common\      ← RoE.md, PLAN.md, OFFSETS_DICTIONARY.md, phase0_probe.cpp
│   ├── unity\        ← mono-bepinex/, il2cpp-native/
│   ├── unreal\       ← ue4ss-lua/
│   ├── godot\        ← pck-patch/
│   ├── native\       ← external-cpp/, internal-cpp/
│   ├── web-electron\ ← js-asar-patch/
│   ├── java\         ← javassist-patch/
│   ├── save-editor\  ← universal-py/
│   └── legacy\       ← Mẫu cũ (cheat_engine, injector, 01/02/03)
├── mods\             ← TOÀN BỘ DỰ ÁN MOD/TRAINER TẬP TRUNG TẠI ĐÂY
└── docs\ / guide\ / misc\
```

- **BẮT BUỘC (Fast-Track)**: Khởi tạo dự án mới bằng 1 lệnh thay vì dựng tay:
  ```powershell
  D:\Modding\templates\new-mod.ps1 -Name "<GameName>" -Engine "<engine/variant>" -Exe "<Game.exe>"
  ```

---

## 2. Cấu Trúc Chuẩn Từng Dự Án (`D:\Modding\mods\{GameName}\`)

```text
{GameName}/
├── RoE.md                          ← Rules of Engagement (offline scope)
├── docs/
│   ├── PLAN-{GameName}.md          ← Kế hoạch từ /mod-plan
│   ├── offsets/OFFSETS_DICTIONARY.md
│   └── functions/                  ← FUNCTIONS.md, CLASS_MAP.md
├── dump/
│   ├── v{x.x.x}/                   ← Read-only tool output (dump.cs, SDK/, script.json)
│   └── source/                     ← Decompiled source (Track C: .gd, .java, .js)
├── src/
│   ├── Mod/                        ← Trainer / Internal DLL / Patcher
│   ├── SaveEditor/                 ← Offline save tool (tách biệt hoàn toàn khỏi Mod/)
│   ├── Probe/                      ← phase0_probe.cpp (Read-Only Live Probe)
│   └── Shared/                     ← offsets.hpp, types.hpp dùng chung
├── 3rd/                            ← Thư viện vendored (imgui/, minhook/, glfw/)
├── build/                          ← Build output (gitignored)
└── misc/                           ← Visual Studio noise (*.sln, *.filters, *.props) & scripts
```

---

## 3. 5 Luật Phân Loại Bất Di Bất Dịch

1. **Tách `Mod/` vs `SaveEditor/`**: **CẤM** gộp runtime trainer và offline save editor vào chung 1 project/namespace.
2. **Thư viện ngoài -> `3rd/`**: **CẤM** đặt `imgui/`, `minhook/`, `glfw/` đồng cấp root dự án.
3. **Dump luôn versioned**: **BẮT BUỘC** lưu dưới `dump/v{x.x.x}/` hoặc `dump/source/`, **CẤM** ghi đè `dump/dump.cs` không version.
4. **`docs/` vs `dump/`**: `docs/` chứa tri thức đã lọc (`PLAN`, `OFFSETS_DICTIONARY`, `CLASS_MAP`); `dump/` chỉ chứa output thô từ tool (read-only).
5. **IDE Noise -> `misc/`**: `*.sln`, `*.vcxproj.filters`, `*.props`, `.vs/` đẩy vào `misc/`; chỉ giữ `CMakeLists.txt` / `Cargo.toml` tại gốc `src/{Mod|SaveEditor}/`.

---

## 4. Biến Thể Theo Track

| Track | `src/` chứa | `3rd/` cần | Template chuẩn |
|---|---|---|---|
| **Track C (Source Patch)** | Patch script / BepInEx / Javassist / JS hook | `javassist.jar` (nếu Java) | `godot/pck-patch`, `unity/mono-bepinex`, `web-electron/js-asar-patch`, `java/javassist-patch` |
| **Track A (External)** | C++ CMake / Rust Cargo workspace member | `imgui`, `glfw` (C++) | `native/external-cpp` |
| **Track B (Internal DLL)** | Shared DLL (`CMakeLists.txt`) hoặc UE4SS Lua | `minhook`, `imgui` | `unity/il2cpp-native`, `unreal/ue4ss-lua`, `native/internal-cpp` |
| **Save Editor** | Offline CLI/GUI parser + auto `.bak` | Không (Python stdlib) | `save-editor/universal-py` |
