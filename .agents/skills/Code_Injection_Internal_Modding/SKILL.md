---
name: Code Injection & Internal Modding Guidelines
description: Performance-First Internal Modding (Track B) — Minimal Native DLL vs Framework trade-offs (BepInEx/UE4SS), Zero-Lookup Hot Paths, DLL Injection (Standard/Proxy/Manual Map), MinHook & VMT Hooking, DirectX ImGui overlay, and Anti-Cheat hygiene.
---

# CODE INJECTION & INTERNAL MODDING GUIDELINES

This skill documents in-process game modification (Internal Modding) techniques that run directly within the virtual memory address space of the target game with **minimal FPS/frame-time overhead**.

---

## 0. Performance-First Internal Rules & Framework Trade-Offs (MANDATORY)

Mod-induced FPS drops almost always stem from expensive work inside hot paths (`hkPresent`, `Update`, `Tick`, `UObject::ProcessEvent`).

### A. Minimal Native DLL vs Framework Selection
| Approach | FPS / Footprint | Offset Resilience | Best For |
| :--- | :--- | :--- | :--- |
| **Minimal Native C++ DLL** (`MinHook` + optional ImGui) | **Lowest overhead** (<0.1ms/frame) | High (Init-time AOB / IL2CPP API cache) | Performance-sensitive trainers, Native C++ / IL2CPP, Kernel AC |
| **BepInEx / MelonLoader + Harmony** (Unity) | Medium startup, low runtime *if zero per-frame reflection* | **Highest** (symbol-based) | Single-player Unity content/logic mods |
| **UE4SS** (UE4/5) | Medium (avoid ticking Lua every frame) | **Highest** (`UProperty` reflection) | Single-player UE inspection & Blueprint mods |

### B. Zero-Lookup Hot Path Discipline
1. **Resolve-Once at Init**: **FORBIDDEN** inside `hkPresent`, `Update()`, `Tick()`, or `ProcessEvent`: `FindObject`, `GameObject.Find`, `mono_class_from_name`, `il2cpp_resolve_icall`, `GetFullName()`, regex, or per-frame heap allocations (`std::string`/`std::vector` churn). Resolve & cache pointers/offsets once at startup.
2. **O(1) Pointer Filter in `ProcessEvent`**: Compare against a cached `static UFunction*` pointer (`if (fn == g_FnTarget)`), never allocate strings via `GetFullName()` on every call.
3. **Fast-Exit Rendering**: In `hkPresent`, if menu & HUD are off, return immediately to `oPresent` in a single branch. Always hook `IDXGISwapChain::ResizeBuffers` (DX11 VMT index `13`) to prevent Alt+Tab/resize crashes.
4. **Clean `DllMain` Lifecycle**: Never run loops or `Sleep()` in `DllMain` (loader-lock deadlock). Use `DisableThreadLibraryCalls` + worker thread and unhook cleanly on eject.

> **Single-Player Injection Tip**: For Single-player/No-AC games, a **DLL Proxy** (`version.dll` / `winhttp.dll` / `dwmapi.dll`) auto-loads your DLL cleanly without needing an external injector.

---

## 1. Internal vs. External Modding Comparison

| Metric | External Modding | Internal Modding |
| :--- | :--- | :--- |
| **Execution** | Separate process, communicates via RPM/WPM | Injected DLL, executes inside target process |
| **Performance** | Slower (overhead from context-switching Syscalls) | Native speed (direct pointer access) |
| **Capabilities** | Limited to raw memory reading/writing and input simulation | Direct call of native functions, event hooks, engine interactions |
| **Overlay** | External transparent overlay window (flicker-prone) | DirectX SwapChain hook (smooth rendering, no delay) |
| **Stability Risk** | ✅ Lower (tool crashes don't affect game process) | ❌ Higher (bad hook crashes the game process) |
| **AC Detection Risk** | ❌ **Higher** — External handle visible in kernel handle table; enumerable by EAC/BE DKOM | ✅ **Lower IF done correctly** — no cross-process handle; harder to detect via handle audit |

---

## 2. DLL Injection Techniques

To execute internal code, the compiled DLL must be loaded into the target process space:

### A. Standard Injection (LoadLibrary)
*   **Mechanism:** Calls `VirtualAllocEx` to allocate space for the DLL path string -> `WriteProcessMemory` to write the path -> `CreateRemoteThread` to call `LoadLibraryA/W` inside the target process.
*   **Detection:** Highly signature-visible. The DLL is officially registered in the PEB (Process Environment Block) module list.

### B. Manual Mapping (Recommended for Basic Bypass)
*   **Mechanism:** Manually parses and loads the PE (Portable Executable) file from an external loader:
    1. Read DLL raw bytes in the loader process.
    2. Allocate memory in the target process with execution permissions (`PAGE_EXECUTE_READWRITE`).
    3. Copy PE Sections (Headers, `.text`, `.data`) to the allocated memory.
    4. Perform Base Relocations if loaded at a different base address.
    5. Resolve the Import Address Table (IAT) by parsing and loading dependent DLLs.
    6. Execute TLS callbacks and call `DllMain` via a remote thread or hijacked thread.
*   **Detection:** Completely hidden from the official PEB module list, bypassing simple module-scanning checks.

---

## 3. Hooking Methodologies

Hooking redirects execution control flow to the custom modification logic.

### A. Inline Hooking (Detours)
*   **Mechanism:** Overwrites the first 5 bytes (x86 `JMP rel32`) or 14 bytes (x64 `jmp [rip]`) of the target function with a jump instruction pointing to the hook handler.
*   **Trampoline:** Preserves the overwritten original instructions followed by a jump back to the rest of the target function, enabling the execution of original logic.
*   **Library:** Use **MinHook** to automatically handle instruction relocation and manage trampolines safely.
*   *C++ MinHook Pattern:*
    ```cpp
    #include <MinHook.h>

    typedef void(*t_Update)(void* instance);
    t_Update oUpdate = nullptr;

    void hkUpdate(void* instance) {
        // Implement mod logic here
        // ...
        // Call original function
        oUpdate(instance);
    }

    void InitHook() {
        MH_Initialize();
        MH_CreateHook((LPVOID)TargetAddress, &hkUpdate, reinterpret_cast<LPVOID*>(&oUpdate));
        MH_EnableHook((LPVOID)TargetAddress);
    }
    ```

### B. Virtual Method Table (VMT) Hooking
*   **Mechanism:** For classes with virtual functions, C++ utilizes a Virtual Method Table (VMT). We replace the target virtual function pointer inside this table with our hook handler address.
*   **Pros:** Does not modify any executable bytes within the target function, bypassing `.text` section memory integrity checks.
*   *C++ VMT Hook Pattern:*
    ```cpp
    uintptr_t* vmt = *(uintptr_t**)objectInstance;
    uintptr_t originalFunc = vmt[index];
    
    DWORD oldProtect;
    VirtualProtect(&vmt[index], sizeof(uintptr_t), PAGE_READWRITE, &oldProtect);
    vmt[index] = (uintptr_t)&hkHookedFunction;
    VirtualProtect(&vmt[index], sizeof(uintptr_t), oldProtect, &oldProtect);
    ```

### C. MinHook vs Cheat Engine Internal Hooks (Return Value Spoofing)
*   **The Conflict:** Cheat Engine scripts often hook deep inside a function body (Internal Hook, e.g., `Function+31`) to capture local variables or registers (like `[rbp-18]`) that hold object pointers. However, C++ MinHook strictly operates at the function prologue (Prologue Hook, `+0`), where only the arguments and the final return value are accessible.
*   **The Error:** Attempting to cast the return value of a function (like a primitive `int` or `bool`) into an object pointer, simply because the CE script extracted a pointer from within the same function, will cause Access Violations (e.g., dereferencing `0x00000003` as a pointer).
*   **The Solution (Spoofing):** If the function is evaluated dynamically and returns a primitive type (e.g., `GetCharacterRelation` returning an `int` score), DO NOT attempt to chase the pointer. Instead, use **Return Value Spoofing**:
    1. Intercept the function at the prologue using MinHook.
    2. Call the original function to evaluate and save the real result.
    3. If the cheat is active, discard the real result and return the spoofed primitive value (e.g., `return (void*)5;` to spoof RAX).
    4. For UI integration, separate `g_currentValue` (real result) from `g_spoofedValue` (cheat input) to prevent polling snap-back.

---

## 4. Engine-Specific Modding Strategies

### A. Unity Mono
*   Interact with C# classes and methods using the native Mono Runtime API:
    *   `mono_domain_get()`: Retrieves the active Mono domain.
    *   `mono_thread_attach()`: Attaches the current native thread to the Mono runtime before calling C# methods.
    *   `mono_class_from_name()` / `mono_class_get_method_from_name()`: Resolves class and method pointers dynamically.

### B. Unity IL2CPP
*   C# code is compiled into native C++ structures. Use offsets dumped via `Il2CppDumper` to inline hook functions.
*   Query `il2cpp_resolve_icall(const char* name)` to dynamically locate internal runtime API addresses.

### C. Unreal Engine (ProcessEvent Hook)
*   Almost all game logic and blueprint events route through `UObject::ProcessEvent(UFunction* Focus, void* Parms)`.
*   **Strategy:** Hook the virtual `ProcessEvent` function. In the hook handler:
    1. Check the name of the `UFunction` (e.g., `Function Engine.PlayerController.ClientTravel`).
    2. Intercept actions, damage calls, or character updates.
    3. Modify parameter structures (`Parms`) or execute custom code before passing control back to the original `ProcessEvent`.

---

## 5. Internal ImGui Overlay (DirectX Hook)

Avoid external overlays to increase stability and bypass basic capture scans.
1. Resolve the address of the DirectX SwapChain `Present` function (e.g., by creating a dummy device/swapchain to fetch the VMT index, or hooking `IDXGISwapChain::Present` directly).
2. Apply an inline hook to the `Present` function.
3. Within `hkPresent`:
   * Initialize **ImGui** context using the graphics device context (`ID3D11Device`, `ID3D11DeviceContext`...).
   * Draw the ImGui menu overlay on top of the current frame buffer.
   * Hook `WndProc` to handle mouse/keyboard inputs specifically for the ImGui interface without passing them to the game.

---

## 6. Anti-Cheat Bypass Guardrails for Internal Mod

1.  **PEB Module Hiding:** Remove the injected DLL from `InLoadOrderModuleList`, `InMemoryOrderModuleList`, and `InInitializationOrderModuleList` inside the PEB to block basic module detection scans.
2.  **Page Protection Restoration:** When writing inline hooks, always restore page memory protections using `VirtualProtect` to avoid leaving pages as `PAGE_EXECUTE_READWRITE`.
3.  **On-Demand Hook Cleanup:** For aggressive integrity scans, execute **Hook-And-Unhook** cycles. Inject hooks dynamically only during explicit user interactions (e.g., opening a menu or clicking an element), capture the base address pointer, and immediately restore the original clean bytes.
