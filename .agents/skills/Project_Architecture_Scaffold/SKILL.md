---
name: Project Architecture Scaffold
description: Chuẩn hóa kiến trúc thư mục cho bất kỳ game modding project nào. Áp dụng khi khởi tạo project mới hoặc refactor project cũ. Bao gồm cấu trúc module, naming convention, quy tắc tách biệt trainer/save editor, và quản lý 3rd-party libraries.
---

# PROJECT ARCHITECTURE SCAFFOLD — Game Modding Standard

> **Khi nào load skill này**: Khi bắt đầu dự án mod mới, hoặc khi project hiện tại bị lộn xộn và cần refactor.
> **Output**: Cây thư mục chuẩn đã được tạo, với purpose rõ ràng cho từng folder.

---

## Triết Lý Thiết Kế (Design Philosophy)

```
Separation of Concerns: Mỗi folder chỉ phục vụ 1 mục đích duy nhất.
No Noise at Root: Root folder chỉ chứa config files và entry points.
Version-Aware: Dumps và docs được versioned theo game version.
Tool-Agnostic: Structure hoạt động với mọi engine (Godot, UE, Unity, Java).
```

---

## Cấu Trúc Chuẩn (Standard Structure)

```
{GameName}/                         ← Project Root
│
├── docs/                           ← TÀI LIỆU & RESEARCH
│   ├── PLAN-{GameName}.md          ← Modding plan (output từ /mod-plan)
│   ├── RoE.md                      ← Rules of Engagement (output từ /roe)
│   ├── offsets/                    ← Offsets & signatures
│   │   ├── OFFSETS_DICTIONARY.md   ← Master offset dictionary (AOB + values)
│   │   └── offsets.hpp             ← C++ header version (nếu dùng C++)
│   ├── functions/                  ← Hàm quan trọng được document
│   │   ├── FUNCTIONS.md            ← Danh sách hàm target + signature
│   │   └── CLASS_MAP.md            ← Sơ đồ class hierarchy
│   └── handover/                   ← Bàn giao context giữa các session
│       └── handover-YYYY-MM-DD.md  ← 1 file per session, tên = ngày tạo
│
├── dump/                           ← DỮ LIỆU DỊCH NGƯỢC (Read-only)
│   ├── v{x.x.x}/                   ← Versioned per game patch
│   │   ├── dump.cs                 ← IL2CPP class dump
│   │   ├── SDK/                    ← UE4/UE5 SDK folder
│   │   │   ├── SDK.hpp
│   │   │   └── NameArray.hpp
│   │   └── script.json             ← Symbol map (cho Ghidra import)
│   └── source/                     ← Decompiled source (Track C games)
│       ├── *.gd                    ← Godot GDScript files
│       ├── *.java / *.kt           ← Java/Kotlin source
│       └── Assembly-CSharp.dll     ← Unity Mono (clean/deobfuscated)
│
├── src/                            ← SOURCE CODE DỰ ÁN
│   ├── Trainer/                    ← Trainer project (runtime cheat)
│   │   ├── CMakeLists.txt          ← Hoặc Cargo.toml nếu Rust
│   │   ├── include/                ← Header files (.hpp)
│   │   ├── src/                    ← Source files (.cpp / .rs)
│   │   └── {GameName}Trainer.sln  ← Visual Studio solution (nếu C++)
│   │
│   ├── SaveEditor/                 ← Save Editor project (offline tool)
│   │   ├── CMakeLists.txt
│   │   ├── include/
│   │   ├── src/
│   │   └── {GameName}SaveEditor.sln
│   │
│   └── Shared/                     ← Code dùng chung (Trainer + SaveEditor)
│       ├── memory.hpp              ← Memory read/write utilities
│       ├── offsets.hpp             ← Symlink/copy từ docs/offsets/
│       └── types.hpp               ← Common structs & enums
│
├── 3rd/                            ← THƯ VIỆN BÊN THỨ 3 (Vendored)
│   ├── imgui/                      ← Dear ImGui
│   │   ├── imgui.h
│   │   ├── imgui.cpp
│   │   ├── backends/
│   │   └── ...
│   ├── minhook/                    ← MinHook (cho Internal Track B)
│   │   ├── include/MinHook.h
│   │   └── src/
│   ├── glfw/                       ← GLFW (cho External Track A overlay)
│   └── {other_lib}/
│
├── build/                          ← BUILD OUTPUT (gitignored)
│   ├── Debug/
│   └── Release/
│
├── misc/                           ← FILE LINH TINH & IDE CONFIG
│   ├── *.vcxproj.filters           ← Visual Studio filters
│   ├── *.props                     ← Property sheets
│   ├── .gitignore
│   └── scripts/                    ← Automation scripts
│       ├── repatch.ps1             ← Re-apply patches sau update
│       └── aob_scan.ps1            ← AOB re-scanner script
│
└── RoE.md                          ← Root Rules of Engagement
```

---

## Quy Tắc Phân Loại (Classification Rules)

### Rule 1: Trainer vs SaveEditor — LUÔN tách biệt

```
Trainer:    Chạy khi game đang chạy. Đọc/ghi memory real-time.
            → src/Trainer/

SaveEditor: Chạy khi game TẮT. Parse/edit save files trực tiếp.
            → src/SaveEditor/

Shared:     Code dùng được bởi cả hai (struct definitions, utils).
            → src/Shared/
```

**FORBIDDEN**: Không đặt trainer code và save editor code trong cùng 1 project/namespace. Chúng có lifecycle hoàn toàn khác nhau.

---

### Rule 2: 3rd-party Libraries — LUÔN vào `3rd/`

```
FORBIDDEN:
  GameName/
  ├── imgui/          ← ❌ đồng cấp với project
  ├── minhook/        ← ❌ đồng cấp với project
  └── src/

CORRECT:
  GameName/
  ├── 3rd/
  │   ├── imgui/      ✅
  │   └── minhook/    ✅
  └── src/
```

**Rationale**: Khi clone repo, `3rd/` có thể dùng git submodule. Khi update lib, chỉ update 1 folder thay vì đụng vào root.

---

### Rule 3: Dump Files — LUÔN versioned

```
FORBIDDEN:
  dump/dump.cs        ← ❌ không biết version nào

CORRECT:
  dump/v1.4.2/dump.cs ✅
  dump/v1.5.0/dump.cs ✅ (game update → tạo folder mới, giữ cả hai)
```

**Rationale**: Game update thường xuyên. Cần so sánh dump giữa các version để tìm thay đổi.

---

### Rule 4: `misc/` — Filter VS Solution Files

Khi tạo Visual Studio project, các file sau PHẢI vào `misc/`:
```
*.sln                → misc/
*.vcxproj.filters    → misc/
*.props              → misc/
.vs/                 → misc/ (hoặc gitignore)
```

CMakeLists.txt ĐƯỢC PHÉP ở gốc `src/{ProjectName}/` vì đây là build config, không phải IDE noise.

---

### Rule 5: `docs/` vs `dump/` — Phân biệt rõ ràng

| Loại file | Đặt ở | Lý do |
|---|---|---|
| PLAN-*.md, RoE.md | `docs/` | Human-written documentation |
| OFFSETS_DICTIONARY.md | `docs/offsets/` | Curated, verified offsets |
| dump.cs, SDK.hpp | `dump/v{ver}/` | Raw tool output, read-only |
| Decompiled .gd / .java | `dump/source/` | Raw decompiled source |
| CLASS_MAP.md, FUNCTIONS.md | `docs/functions/` | Analyzed, human-curated |

---

## CMakeLists.txt Pattern (3rd-party Integration)

```cmake
cmake_minimum_required(VERSION 3.20)
project(GameNameTrainer)

# Source files
add_executable(${PROJECT_NAME}
    src/main.cpp
    src/memory.cpp
    src/overlay.cpp
)

# Include paths
target_include_directories(${PROJECT_NAME} PRIVATE
    include/
    ../Shared/
    ../../3rd/imgui/
    ../../3rd/imgui/backends/
    ../../3rd/minhook/include/
)

# Link 3rd-party
target_link_libraries(${PROJECT_NAME} PRIVATE
    ../../3rd/minhook/lib/MinHook.x64.lib
)
```

---

## Cargo.toml Pattern (Rust Workspace — Track A External)

```toml
# Root: <Workspace>\Cargo.toml (workspace root)
[workspace]
members = [
    "Trainer/{GameName}",
    # thêm project mới vào đây
]

# <Workspace>\Trainer\{GameName}\Cargo.toml
[package]
name = "gamename-trainer"
version = "0.1.0"
edition = "2021"

[dependencies]
windows = { version = "0.58", features = ["Win32_System_Memory", "Win32_Foundation"] }
eframe = "0.29"
```

---

## Checklist Khởi Tạo Project Mới

Khi bắt đầu mod game mới, tạo các folder/file theo thứ tự này:

```
[ ] 1. Tạo root folder: <Workspace>\Trainer\{GameName}\
[ ] 2. Tạo RoE.md (chạy /roe workflow)
[ ] 3. Tạo docs/ + docs/offsets/ + docs/functions/ + docs/handover/
[ ] 4. Tạo PLAN-{GameName}.md (chạy /mod-plan)
[ ] 5. Tạo dump/ folder (sẵn sàng chứa output từ /mod-dump)
[ ] 6. Tạo 3rd/ folder, clone/copy libs cần dùng
[ ] 7. Tạo src/ + src/Trainer/ (và src/SaveEditor/ nếu cần)
[ ] 8. Setup CMakeLists.txt hoặc Cargo.toml
[ ] 9. Tạo misc/ + .gitignore
[ ] 10. Tạo build/ và thêm vào .gitignore
```

---

## .gitignore Chuẩn

```gitignore
# Build output
/build/
/target/           # Rust

# IDE noise
/.vs/
*.user

# Dump raw output (large files, regeneratable)
/dump/**/script.json
/dump/**/*.dll      # decompiled DLLs (có thể regenerate)

# 3rd party (nếu dùng git submodule)
# /3rd/            ← uncomment nếu dùng submodule

# OS
Thumbs.db
.DS_Store
```

---

## Thực Tế (Áp Dụng Cho Unnamed Space Idle)

Ví dụ áp dụng cho dự án (`<Workspace>\Trainer\UnnamedSpaceIdle\`) có structure:

```
UnnamedSpaceIdle/          ← hiện tại
├── ModSuite/              ← ✅ tương đương src/
├── doc/                   ← ⚠️  tên nên là docs/ (plural)
├── internal_cpp/          ← ⚠️  nên vào src/Trainer/ hoặc src/Internal/
├── source/                ← ✅ tương đương dump/source/
└── repatch.ps1            ← ⚠️  nên vào misc/scripts/
```

**Đề xuất rename/restructure** (không bắt buộc ngay, refactor khi tiện):
- `doc/` → `docs/` + thêm `docs/offsets/` và `docs/functions/`
- `internal_cpp/` → `src/Trainer/` (hoặc `src/Internal/`)
- `repatch.ps1` → `misc/scripts/repatch.ps1`
- Tạo `3rd/` nếu chưa có

---

## Track-Specific Variations

| Track | `src/` chứa gì | `3rd/` cần gì |
|---|---|---|
| **A (External Rust)** | Rust workspace member | imgui (egui built-in) |
| **A (External C++)** | GLFW + ImGui exe project | imgui, glfw |
| **B (Internal DLL)** | DLL project | imgui, minhook |
| **C (Source Patch)** | Patch scripts / Javassist code | N/A |
| **D (Kernel Driver)** | Driver project (.sys) + Ring3 loader (.exe) | WDK (system), không vendor |

---

## Tài Liệu Tham Khảo Chi Tiết (References)

Skill này được chia thành các file con để tránh quá dài. Đọc khi cần:

| File | Nội dung |
|---|---|
| [code-architecture.md](./references/code-architecture.md) | Cấu trúc module bên trong `src/Trainer/` cho C++/Rust/GDScript. Settings template, Cleanup pattern, 5 Immutable Rules. |
| [doc-templates.md](./references/doc-templates.md) | Template đầy đủ cho `FUNCTIONS.md`, `CLASS_MAP.md`, `PATCH_LOG.md`. Cách document hàm sau khi RE. |
