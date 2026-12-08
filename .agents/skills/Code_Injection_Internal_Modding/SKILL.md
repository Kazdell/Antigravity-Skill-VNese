---
name: Code_Injection_Internal_Modding
description: "Track B Internal offline: Native DLL/BepInEx/UE4SS, MinHook/VMT & ImGui. T: internal DLL, hook, ImGui."
---

# INTERNAL MODDING GUIDELINES (TRACK B — OFFLINE)

> **Scope**: Game **Single-player / Offline** cần hiệu năng native, gọi trực tiếp hàm engine hoặc UI ImGui tích hợp. Khởi tạo nhanh bằng `D:\Modding\templates\new-mod.ps1` (`unity/il2cpp-native`, `unity/mono-bepinex`, `unreal/ue4ss-lua`, `native/internal-cpp`).

---

## 1. Chọn Framework & Quy Luật Hiệu Năng (BẮT BUỘC)

| Hướng tiếp cận | Chi phí FPS | Độ bền qua patch | Khi nào dùng |
|---|---|---|---|
| **Minimal Native C++ DLL** (`MinHook` + optional ImGui) | Thấp nhất (`< 0.1ms`) | Cao (Init AOB / IL2CPP API) | Native C++, Unity IL2CPP nhẹ |
| **BepInEx 5 + Harmony** (Unity Mono) | Thấp *(nếu 0 reflection/frame)* | **Cao nhất** (theo symbol) | Game Unity Mono offline |
| **UE4SS** (UE4/5) | Trung bình *(tránh tick Lua)* | **Cao nhất** (`UProperty`) | Game Unreal 4/5 offline |

### Zero-Lookup Hot Path Discipline
1. **Resolve-Once at Init**: **CẤM** gọi `FindObject`, `GameObject.Find`, `mono_class_from_name`, `il2cpp_resolve_icall`, `GetFullName()`, regex hay heap allocation trong `hkPresent`, `Update()`, `Tick()`, `ProcessEvent`. Cache con trỏ/offset 1 lần lúc khởi động.
2. **O(1) Filter trong `ProcessEvent`**: So sánh trực tiếp con trỏ `static UFunction*` đã cache (`if (fn == g_FnTarget)`).
3. **Fast-Exit Rendering**: Trong `hkPresent`, nếu menu tắt -> trả về `oPresent` ngay trong 1 nhánh `if`. **BẮT BUỘC** hook `IDXGISwapChain::ResizeBuffers` (DX11 VMT index `13`) để không crash khi Alt+Tab / đổi độ phân giải.
4. **Clean `DllMain` & Eject**: **CẤM** chạy vòng lặp hay `Sleep()` trong `DllMain` (deadlock loader lock). Dùng `DisableThreadLibraryCalls` + worker thread; gỡ toàn bộ hook và khôi phục byte gốc sạch sẽ trước `FreeLibraryAndExitThread`.
5. **Auto-Load Offline**: Ưu tiên **DLL Proxy** (`version.dll` / `winhttp.dll` / `dwmapi.dll`) hoặc mod loader chuẩn của engine thay vì injector ngoài.

---

## 2. Hooking Patterns (MinHook & VMT)

- **Inline Hook (MinHook)**: Bọc prologue hàm đích qua `MH_Initialize()` -> `MH_CreateHook(target, &hkFunc, &oFunc)` -> `MH_EnableHook(target)`. Luôn kiểm tra con trỏ `instance != nullptr` trước khi dereference.
- **VMT Hook**: Thay con trỏ hàm ảo tại `vmt[index]` bằng `VirtualProtect` (`PAGE_READWRITE` -> ghi -> khôi phục quyền cũ).
- **Return Value Spoofing (khắc phục bẫy CE -> MinHook)**: MinHook chỉ hook tại prologue (`+0`), không móc thanh ghi giữa hàm như Cheat Engine. Nếu hàm trả về kiểu nguyên thủy (`int`/`bool`/`float`), gọi `oFunc(...)` để lấy kết quả thật (`g_currentValue`), khi bật mod thì trả về `g_spoofedValue` (tách 2 biến để tránh snap-back UI).

---

## 3. Ghi Chú Theo Engine & DirectX ImGui

- **Unity Mono (C++)**: **BẮT BUỘC** gọi `mono_thread_attach(mono_get_root_domain())` trước khi đụng bất kỳ Mono object nào từ worker thread.
- **Unity IL2CPP**: Resolve `il2cpp_class_get_field_from_name` 1 lần tại Init (xem `templates/unity/il2cpp-native/src/il2cpp_resolver.hpp`).
- **Unreal Engine**: Hook `UObject::ProcessEvent`, lọc theo `UFunction*` đã cache, chỉnh struct `Parms` rồi gọi `oProcessEvent`.
- **Internal ImGui (DX11)**: Lấy địa chỉ `IDXGISwapChain::Present` qua dummy SwapChain -> khởi tạo ImGui context + hook `WndProc` (chặn input rơi xuống game khi menu mở) -> giải phóng render target trong `hkResizeBuffers`.
