---
name: Game_Engine_Math_Overlay
description: "Track A External offline: Batch-Read RPM, pacing, Unity/UE loop, W2S & GLFW. T: external, overlay, W2S."
---

# EXTERNAL MODDING & OVERLAY MATH (TRACK A — OFFLINE)

> **Scope**: Track A External trainer & independent HUD overlay (khởi tạo nhanh: `templates/native/external-cpp`).
> **Internal Overlay**: Xem [`Code_Injection_Internal_Modding`](../Code_Injection_Internal_Modding/SKILL.md).
> **Code mẫu W2S & GLFW**: Nạp on-demand [`references/w2s-and-glfw-overlay.md`](./references/w2s-and-glfw-overlay.md).

---

## 1. External Performance Guardrails (BẮT BUỘC)

1. **Batch-Read Structs (1 `RPM` thay vì 40)**: **CẤM** gọi `ReadProcessMemory` lẻ cho từng field trong vòng lặp entity. Đọc 1 block liên tiếp (`256–1024B`) vào stack buffer rồi parse tại chỗ:
   ```cpp
   alignas(16) uint8_t raw[0x200];
   if (SafeReadBlock(hProc, entityPtr, raw, sizeof(raw))) {
       float hp = *reinterpret_cast<float*>(raw + OFF_HEALTH);
   }
   ```
2. **Thread Pacing & Snapshot**: **CẤM** spin-loop 100% CPU. Tách **Slow Poller** (`5–15 Hz`, `sleep_for(100ms)` cho stats/inventory) và **Fast Poller** (`60–120 Hz` cho ViewMatrix/tọa độ), chia sẻ double-buffered snapshot cho Render Thread.
3. **Foreground-Only & VSync**: Bật `glfwSwapInterval(1)` và ngủ `50–100ms` bỏ qua render khi cửa sổ game không focus hoặc bị minimize (`GetForegroundWindow()`).
4. **Minimal Handle & Page Safety**: Mở `OpenProcess` quyền tối thiểu + `VirtualQueryEx` trước mọi `RPM`/`WPM`.

---

## 2. Game Loop & W2S Traps

- **Unity (`MonoBehaviour`)**: `Awake -> Start -> FixedUpdate (Physics) -> Update (Logic) -> LateUpdate (Camera)` *(đọc Camera Matrix ở giai đoạn sau `LateUpdate`)*.
- **Unreal (`AActor`)**: `PostActorCreated -> BeginPlay -> Tick(DeltaSeconds) -> EndPlay`.
- **OOP vs ECS**: OOP gom field theo từng object (`Player -> [HP, Pos]`); ECS tách mảng liên tiếp theo component (`PositionArray[]`).
- **W2S Matrix Trap**: DirectX/UE thường là **Row-Major**; OpenGL/Unity `Matrix4x4` thường là **Column-Major**. Nếu khung bị ngược/văng khỏi màn hình -> chuyển vị `m[col][row]` ngay trong bước Phase-0 Probe.
- **Clipping**: Loại bỏ mọi thực thể có `clipW < 0.1f` (phía sau camera) trước khi chia phối cảnh (`NDC -> Screen`).
