# Project Architecture Scaffold — Build Templates & Examples

> Nạp on-demand từ [`../SKILL.md`](../SKILL.md) khi cần mẫu `CMakeLists.txt`, `Cargo.toml`, `.gitignore`, hoặc ví dụ refactor cấu trúc dự án cũ.

## 1. CMakeLists.txt Pattern (3rd-Party Integration)

```cmake
cmake_minimum_required(VERSION 3.20)
project(GameNameTrainer)

add_executable(${PROJECT_NAME} src/main.cpp src/memory.cpp src/overlay.cpp)
target_include_directories(${PROJECT_NAME} PRIVATE
    include/ ../Shared/ ../../3rd/imgui/ ../../3rd/imgui/backends/ ../../3rd/minhook/include/
)
target_link_libraries(${PROJECT_NAME} PRIVATE ../../3rd/minhook/lib/MinHook.x64.lib)
```

## 2. Cargo.toml Pattern (Rust Workspace — Track A External)

```toml
# Root: D:\Modding\Cargo.toml
[workspace]
members = ["mods/YourChronicleTrainer"]
resolver = "2"

# D:\Modding\mods\{GameName}\Cargo.toml
[package]
name = "gamename-trainer"
version = "0.1.0"
edition = "2021"

[dependencies]
windows = { version = "0.58", features = ["Win32_System_Memory", "Win32_Foundation"] }
eframe = "0.29"
```

## 3. Standard `.gitignore`

```gitignore
/build/
/target/
/.vs/
*.user
/dump/**/script.json
/dump/**/*.dll
Thumbs.db
.DS_Store
```

## 4. `misc/` IDE Filter Rule & Legacy Refactor Example

- Visual Studio noise (`*.sln`, `*.vcxproj.filters`, `*.props`, `.vs/`) -> `misc/`.
- `CMakeLists.txt` / `Cargo.toml` được phép ở gốc `src/{Mod|SaveEditor}/`.
- Ví dụ dự án cũ (`UnnamedSpaceIdle`): chuẩn hóa `doc/` -> `docs/` (`offsets/`, `functions/`), `internal_cpp/` -> `src/Mod/`, `repatch.ps1` -> `misc/scripts/`.
