# Code Architecture Reference — Internal Trainer Structure

> Quy định cấu trúc BÊN TRONG `src/Trainer/`. Mọi trainer PHẢI tuân theo flow này.
> Pattern được derive từ các trainer thực tế.

---

## The Universal Trainer Flow

```
┌─────────────────────────────────────────────────────┐
│  1. SETTINGS / CONFIG                               │
│     Global state, toggles, thresholds               │
│                    ↓                                │
│  2. CORE ENGINE                                     │
│     Memory R/W, handle, hooks, process attach       │
│                    ↓                                │
│  3. FEATURE MODULES                                 │
│     Mỗi feature là 1 file độc lập                  │
│     (god_mode, currency, speed, ...)                │
│                    ↓                                │
│  4. UI / OVERLAY LAYER                              │
│     ImGui menu, toggles, sliders, buttons           │
│                    ↓                                │
│  5. CLEANUP / TEARDOWN                              │
│     Disconnect hooks, restore memory, free handles  │
└─────────────────────────────────────────────────────┘
```

---

## Cấu Trúc Module Chuẩn

### Track B — C++ Internal DLL

```
src/Trainer/
├── dllmain.cpp              ← Entry point. CHỈ: init core → start render thread
├── settings.hpp             ← Global config struct. KHÔNG có logic ở đây
│
├── core/                    ← ENGINE LAYER
│   ├── memory.hpp/.cpp      ← RPM/WPM + VirtualQueryEx safety check
│   ├── hook.hpp/.cpp        ← MinHook init/enable/disable/cleanup
│   ├── process.hpp/.cpp     ← OpenProcess, handle lifecycle
│   └── offsets.hpp          ← All offset constants (copy từ docs/offsets/)
│
├── features/                ← FEATURE LAYER — mỗi feature = 1 file
│   ├── god_mode.hpp/.cpp
│   ├── currency.hpp/.cpp
│   ├── speed.hpp/.cpp
│   └── ...
│
├── ui/                      ← GUI LAYER
│   ├── overlay.hpp/.cpp     ← DX hook + ImGui init (Track B)
│   ├── menu.hpp/.cpp        ← Tab layout, toggles, sliders
│   └── widgets.hpp          ← Reusable UI helpers
│
└── utils/
    ├── logger.hpp           ← Debug logging
    └── math.hpp             ← W2S, vector helpers (nếu ESP)
```

### Track A — Rust External

```
src/{game}_trainer/
├── main.rs                  ← init process → spawn overlay thread
├── settings.rs              ← pub struct Settings { ... }
│
├── core/
│   ├── mod.rs
│   ├── memory.rs            ← safe_read<T>() / safe_write<T>()
│   ├── process.rs           ← open_process() / find_module()
│   └── offsets.rs           ← pub const OFFSET_HEALTH: usize = 0x48;
│
├── features/
│   ├── mod.rs               ← pub use god_mode; pub use currency;
│   ├── god_mode.rs          ← pub fn tick(s: &Settings, p: &Process)
│   └── currency.rs
│
├── ui/
│   ├── mod.rs
│   ├── overlay.rs           ← eframe::App impl
│   └── menu.rs              ← fn render_menu(ui: &Ui, s: &mut Settings)
│
└── utils/
    └── math.rs
```

### Track C — GDScript Patch (Godot)

```
misc/scripts/
├── repatch.ps1              ← Script tự động copy .gd files vào game dir
└── verify.ps1               ← Verify patch đã được apply

dump/source/                 ← Original .gd files (read-only reference)
    └── PlayerInfo.gd

src/patches/                 ← Modified .gd files (chỉ những file đã thay đổi)
    ├── PlayerInfo.gd        ← Patched version
    └── PATCH_LOG.md         ← Ghi lại những gì đã thay đổi và tại sao
```

---

## Quy Tắc Bất Biến (Immutable Rules)

```
Rule 1: MỖI feature = 1 file. Không mix features.
        FORBIDDEN: currency.cpp chứa god_mode logic

Rule 2: Feature KHÔNG gọi UI. Feature expose STATE, UI đọc state.
        FORBIDDEN: feature tự tạo ImGui::Begin() window

Rule 3: Không có magic numbers trong feature code.
        FORBIDDEN: ReadProcessMemory(proc, base + 0x3A8, ...)
        REQUIRED:  ReadProcessMemory(proc, base + OFFSET_CURRENCY, ...)

Rule 4: Settings struct là nơi DUY NHẤT chứa feature flags.
        FORBIDDEN: static bool g_godMode = false; trong god_mode.cpp
        REQUIRED:  settings.god_mode_enabled

Rule 5: Cleanup PHẢI được implement đầy đủ.
        - Mọi hook  → unhook khi teardown
        - Mọi thread → stop signal khi teardown
        - Mọi handle → CloseHandle khi teardown
        - Mọi memory patch → restore bytes khi teardown
```

---

## settings.hpp / settings.rs — Template Chuẩn

```cpp
// C++ — settings.hpp
#pragma once
struct Settings {
    // Feature Toggles
    bool god_mode        = false;
    bool infinite_money  = false;
    bool speed_hack      = false;

    // Feature Parameters
    float speed_multiplier = 2.0f;
    int   money_amount     = 999999;

    // UI State
    bool menu_visible    = true;
};
inline Settings g_settings; // singleton global
```

```rust
// Rust — settings.rs
#[derive(Default)]
pub struct Settings {
    pub god_mode:         bool,
    pub infinite_money:   bool,
    pub speed_hack:       bool,
    pub speed_multiplier: f32,
    pub money_amount:     i32,
    pub menu_visible:     bool,
}
```

---

## Cleanup / Teardown Pattern

```cpp
void Cleanup() {
    // 1. Disable all features via settings
    g_settings = Settings{}; // reset to defaults (all false)
    g_running = false;

    // 2. Unhook everything
    MH_DisableHook(MH_ALL_HOOKS);
    MH_Uninitialize();

    // 3. Restore memory patches
    RestoreOriginalBytes(g_patched_addresses);

    // 4. Free handles
    if (g_hProcess) { CloseHandle(g_hProcess); g_hProcess = nullptr; }

    // 5. Shutdown ImGui
    ImGui_ImplDX11_Shutdown();
    ImGui_ImplWin32_Shutdown();
    ImGui::DestroyContext();
}
```
