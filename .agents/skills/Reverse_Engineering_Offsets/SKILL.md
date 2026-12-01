---
name: Reverse_Engineering_Offsets
description: Zero-Drift Offset Engineering — Engine ABI struct layout cheat sheet (Unity IL2CPP/Mono, UE4/5, Native x64), Resolve-Once at Init, static_assert compile-time locking, Phase-0 Live Memory Probe, Ghidra/x64dbg/ReClass analysis, AOB scanning, and automated SDK dumping.
---

# REVERSE ENGINEERING & ZERO-DRIFT OFFSETS MANAGEMENT

> **Related Action Skills**: [`/mod-master`](../mod-master/SKILL.md) | [`/mod-plan`](../mod-plan/SKILL.md) (Hunting Strategy) | [`/mod-dump`](../mod-dump/SKILL.md) (SDK Extraction & Probe) | [`/mod-debug`](../mod-debug/SKILL.md) (Post-Update AOB Recovery)

This skill enforces **Zero-Guessing Offset Engineering** using FOSS tools to inspect game binaries, verify exact struct layouts, and eliminate first-run offset drift.

---

## 0. Zero-Drift 3-Layer Offset Protocol & Engine ABI Cheat Sheet (MANDATORY)

Never hand-calculate struct padding or blindly copy raw offsets from forums.

### The 3-Layer Verification Gate
1. **Layer 1 — Evidence-First or Resolve-Once at Init**:
   - **Preferred (Zero Drift + Zero Per-Frame Overhead)**: Resolve field offsets and method pointers **once at initialization** via engine metadata APIs (`il2cpp_class_get_field_from_name`, `mono_class_get_field_from_name`, UE4SS `FindPropertyByName`) or a single startup **AOB Pattern Scan**, then cache raw integers/pointers.
   - **Static Evidence**: Extract raw offsets directly from `dump.cs`, `SDK.hpp`, or `Ghidra MCP` (`connect_instance`). Offsets from web/forums stay **`Inferred`** until verified.
2. **Layer 2 — Compile-Time Layout Lock (`static_assert`)**:
   ```cpp
   struct PlayerData {
       uint8_t pad_0000[0x10]; // Il2CppObject header (klass + monitor)
       float   health;         // 0x10
       float   maxHealth;      // 0x14
   };
   static_assert(offsetof(PlayerData, health) == 0x10, "Offset mismatch: health");
   // Rust (#[repr(C)]): const _: () = assert!(std::mem::offset_of!(PlayerData, health) == 0x10);
   ```
3. **Layer 3 — Phase-0 Read-Only Live Memory Probe**:
   - Before writing UI/Overlay/Hooks on Track A/B/D, run a minimal **Read-Only Probe** (`ghidra` debugger MCP `debugger_read_memory` or a ~30-line CLI probe) against the running game PID to print live HUD-comparable values + a 64-byte hex dump around target pointers. Promote offsets from `Inferred` → **`Observed`** only after values match the running game.

### Engine ABI & Memory Layout Cheat Sheet (x64 Windows)
- **Coordinate Discipline**: Never confuse **File Offset** (disk) with **RVA** (`RuntimeVA = ModuleBase + RVA`). Always record **RVA + AOB** in `OFFSETS_DICTIONARY.md`.
- **RIP-Relative Extraction (x64)**: For `mov rax, [rip + disp32]` (`48 8B 05 ?? ?? ?? ??`), compute `TargetVA = InstrAddr + 7 + *(int32_t*)(InstrAddr + 3)`.

| Engine / Type | Internal Memory Layout (x64) | Common Drift Trap |
|---|---|---|
| **IL2CPP `Il2CppObject`** | `+0x00` `klass*`, `+0x08` `monitor*`, **`+0x10` first C# field** | Forgetting `+0x10` shifts all fields by 16B (`dump.cs` already includes `+0x10`). |
| **IL2CPP `System.String`** | `+0x10` `int32_t length`, **`+0x14` `wchar_t chars[]` (UTF-16LE)** | Not a C-string at `+0x00`. |
| **IL2CPP `Il2CppArray`** | `+0x18` `uintptr_t max_length`, **`+0x20` `T elements[0]`** | Elements start at `+0x20` (after bounds `+0x10` & length `+0x18`). |
| **IL2CPP `List<T>`** | `+0x10` `Il2CppArray* _items`, `+0x18` `int32_t _size` | Dereference `_items`, then add `+0x20` for element 0. |
| **UE4/5 `UObject`** | `+0x00` `vtable*`, `+0x08` `Flags`, `+0x0C` `InternalIndex`, `+0x10` `ClassPrivate*`, `+0x18` `NamePrivate` | `FName` is `0x08` or `0x0C` (`WITH_CASE_PRESERVING_NAME`); always verify in `SDK.hpp`. |
| **UE4/5 `TArray<T>` / `FString`** | `+0x00` `T* Data`, `+0x08` `int32_t Count`, `+0x0C` `int32_t Max` | Validate `Data != nullptr && Count > 0 && Count < cap` before reading. |
| **Native C++ (x64 MSVC)** | `+0x00` `vtable*` (if any `virtual` method), natural 8-byte alignment | Check `#pragma pack` only when confirmed in Ghidra/ReClass. |

---

## 1. Selected FOSS Tools & Methodologies

1.  **Ghidra (Static Analysis & Decompilation):**
    *   Import executable files to analyze control flow. Search for unique string references to locate static base pointers.
2.  **x64dbg (Dynamic Debugging):**
    *   Attach to running processes and set **Hardware Breakpoints** on writes to trace what instruction updates specific player offsets (e.g. `mov [rcx + 0x48], eax` means the health offset is `0x48`).
3.  **ReClass.NET (Structure Modeling):**
    *   Map raw memory pointers dynamically into C++ class definitions. Pad unused fields (e.g. `char pad_0000[16]`) to align offsets accurately.
4.  **In-Memory Value Scanning (Targeted Index Discovery):**
    *   To find specific resource/currency indices in memory without source-level decompilation, request the user to provide their current exact in-game quantity (e.g. `1.5` or `7.0`).
    *   Use the targeted memory scanning tool (`--val <VALUE>`) to query the process memory for this precise floating-point number.
    *   This eliminates guessing and immediately identifies the correct index.

---

## 2. Runtime Pattern Scanning (AOB - Array of Bytes)

To prevent code breakdown after minor game updates, use signature scanning to locate functions dynamically at runtime:

### C++ External Pattern Scanner:
```cpp
#include <windows.h>
#include <vector>

bool CompareByteArray(const BYTE* pData, const BYTE* bMask, const char* szMask) {
    for (; *szMask; ++szMask, ++pData, ++bMask) {
        if (*szMask == 'x' && *pData != *bMask) return false;
    }
    return (*szMask) == NULL;
}

// Scans target process memory remotely using a local read buffer
uintptr_t FindPatternExternal(HANDLE hProcess, uintptr_t startAddress, DWORD size, const BYTE* signature, const char* mask) {
    std::vector<BYTE> buffer(size);
    SIZE_t bytesRead;

    if (!ReadProcessMemory(hProcess, (LPCVOID)startAddress, buffer.data(), size, &bytesRead)) {
        return 0;
    }

    DWORD maskLen = strlen(mask);
    for (DWORD i = 0; i < bytesRead - maskLen; i++) {
        if (CompareByteArray(&buffer[i], signature, mask)) {
            return startAddress + i;
        }
    }
    return 0;
}
```

---

## 3. Automated SDK Dumping (External Frameworks)

Instead of searching addresses manually, dumpers parse structures directly from memory:

### A. Unreal Engine SDK Dumping — Dumper-7 + UE4SS

#### A1. Dumper-7 (UE4/UE5 — Primary SDK Extractor)
- **Local path**: `Tool\UnrealEngine\Dumper-7\Dumper-7.dll`
- **Injector**: System Informer → Right-click process → Miscellaneous → Inject DLL
- **Mechanism**:
  - UE4: Locates `GUObjectArray` + `GNames` in virtual memory
  - UE5: Locates `GUObjectArray` + `FNamePool` (replaces GNames in UE5)
  - Walks internal object lists and outputs a full C++ SDK
- **Output**: SDK folder in game directory or `Documents\Dumper-7\`
  - `SDK.hpp` — full class hierarchy with offsets
  - `NameArray.hpp` — all GName/FName strings
- **Step-by-step**:
  1. Launch the target game
  2. Open System Informer (`Tool\Memory_Analysis\SystemInformer\`)
  3. Right-click game process → Miscellaneous → Inject DLL
  4. Select `Dumper-7.dll`
  5. Wait ~5–10 seconds for dump to complete
  6. Retrieve SDK from output folder

#### A2. UE4SS (UE4/UE5 — Scripting & Live Inspection)
- **Stable build**: `Tool\UnrealEngine\UE4SS\ue4ss\`
- **Dev/debug build**: `Tool\UnrealEngine\UE4SS\dev\ue4ss\`
- **MapGenBP extra**: `Tool\UnrealEngine\UE4SS\extras\MapGenBP\`
- **Game configs (35 games)**: pre-loaded in `Tool\UnrealEngine\UE4SS\ue4ss\` (Lies of P, FF7, Satisfactory...)
- **Mechanism**: Injects a Lua/C++ scripting runtime into UE games via DLL proxy (`dwmapi.dll`)
- **Use cases**:
  - Live object inspection via UE4SS console
  - Dump Blueprint class layouts using MapGenBP extra
  - Write Lua mods without recompiling
- **Step-by-step**:
  1. Copy all files from `ue4ss\` into the game's `Binaries\Win64\` folder
  2. Launch game — UE4SS auto-injects via `dwmapi.dll` proxy
  3. Press `F10` to open UE4SS console
  4. Type `help` to list available commands
  5. For dev debugging: use `dev\ue4ss\` build instead (has extra logging + Docs)


### B. Unity IL2CPP Dumper (Il2CppDumper)
*   **Local path**: `Tool\Unity\IL2CPP\Il2CppDumper\`
*   **Mechanism:** Parses binary files `GameAssembly.dll` (or `libil2cpp.so`) and runtime metadata `global-metadata.dat` to reconstruct class names, fields, function definitions, and their respective offsets.
*   **Usage:** Generates C# class structures (`dump.cs`) and Python scripts for auto-naming symbols inside disassemblers (Ghidra — use `ghidra.py`).

### C. Unity IL2CPP Advanced Decompiler (Cpp2IL)
*   **Local path**: `Tool\Unity\IL2CPP\Cpp2IL\`
*   **Use when**: Il2CppDumper outputs Beebyte-obfuscated names (`a`, `b`, `aaa`)
*   **Mechanism**: Reconstructs method logic from IL bytecode and infers original names from usage patterns, producing more readable output than raw header dumps.

---

## 4. Bypassing Dumper Protections (Modern Games)

Modern competitive games add custom protections to block automated dumpers.
When Dumper-7 or Il2CppDumper fails silently or outputs corrupted data:

### Protection Type A — Encrypted GNames / FNamePool (Unreal Engine)
- **Symptom**: Dumper-7 outputs garbled or empty name strings
- **Cause**: Game XORs or rotates FName entries before storing them
- **Fix**:
  1. Open `GameAssembly.dll` in Ghidra (`Tool\StaticAnalysis\Ghidra\`)
  2. Search for string `"None"` (always the first FName entry)
  3. Trace references back to find the decryption routine
  4. Patch `Dumper-7/src/NameEncryption.cpp` to replicate the decryption logic

### Protection Type B — Scrambled GUObjectArray (Unreal Engine)
- **Symptom**: SDK dump completes but all class offsets are `0x0`
- **Cause**: Game shuffles or encrypts `GUObjectArray` entries at runtime
- **Fix**:
  1. Attach x64dbg (`Tool\Memory_Analysis\x64dbg\`) to the game
  2. Set breakpoint on `FUObjectArray::AllocateUObjectIndex`
  3. Trace execution to find the real array base address and stride
  4. Override `GUObjectArray` base in Dumper-7 source and recompile

### Protection Type C — Encrypted global-metadata.dat (Unity IL2CPP)
- **Symptom**: Il2CppDumper crashes or outputs an empty `dump.cs`
- **Cause**: Game encrypts the metadata file on disk (common with Beebyte obfuscator)
- **Fix (runtime dump)**:
  1. Let the game fully load (it decrypts metadata into RAM at startup)
  2. Use x64dbg to locate the `il2cpp_init` call
  3. Set breakpoint immediately after init completes
  4. Dump the decrypted metadata directly from RAM
  5. Feed the RAM-dumped metadata file to Il2CppDumper instead of the disk file

### Protection Type D — Obfuscated Class/Method Names (Unity IL2CPP)
- **Symptom**: `dump.cs` contains names like `a`, `b`, `aaa` instead of real class names
- **Cause**: Beebyte or custom obfuscator renamed all symbols at build time
- **Fix**: Switch from Il2CppDumper to **Cpp2IL** (`Tool\Unity\IL2CPP\Cpp2IL\`)
  - Cpp2IL reconstructs method logic from IL bytecode
  - Infers original names from usage patterns, producing human-readable output

---

## 5. Translating Cheat Engine (.CT) Files to C++

When converting Cheat Engine tables into C++ code, beware of the following critical traps:

### A. The Offset Order Trap
Cheat Engine's GUI displays pointer offsets from bottom to top. However, in the `.CT` XML file, they are serialized from top to bottom.
*   **Rule**: The FIRST `<Offset>` in the XML file is the LAST offset applied in C++. The LAST `<Offset>` in the XML is the FIRST offset added to the Base Pointer.
*   **Example**:
    ```xml
    <Offsets>
      <Offset>10</Offset> <!-- Applied SECOND in C++ -->
      <Offset>78</Offset> <!-- Applied FIRST in C++ -->
    </Offsets>
    ```
    *C++ Equivalent*: `uintptr_t val = SafeReadPtr( SafeReadPtr(Base + 0x78) + 0x10 );`

### B. The Prologue Hook & Loop Recreation Trap
Cheat Engine Auto-Assembler scripts usually hook the **Prologue** of a function, meaning they cannot capture the return value (which only exists at the Epilogue).
*   **CE Workaround**: Scripters often recreate the game's internal loops (e.g., iterating a list to find an object) purely in Assembly.
*   **C++ Solution (Detours/MinHook)**: Do **NOT** copy CE's manual Assembly loops or assume arguments (like `rdx`) contain the final object. Instead, hook the function, let it run, and capture the **Return Value**.
    ```cpp
    // C++ Best Practice: Let the game do the work, just capture the result.
    void* hk_GetCharacterRelation(void* self, void* charObject) {
        void* result = o_GetCharacterRelation(self, charObject); // Call original
        if (result) {
            g_relationsPtr = (uintptr_t)result; // Capture the exact object!
        }
        return result;
    }
    ```
---

## 5. Escalation Playbooks & Engine Troubleshooting References (Load On-Demand)

Khi dumper chuẩn gặp lỗi (metadata/pck/pak mã hóa, stripped binary, offset gãy sau patch lớn) hoặc cần quy trình xử lý chuyên sâu theo từng Engine:
- **Ghidra Headless (`analyzeHeadless`) & Thang Leo Thang 4 Nấc**: Đọc [references/ghidra-headless-escalation.md](./references/ghidra-headless-escalation.md) (batch import, `-noanalysis`, script tìm string/xref/RTTI/vtable/AOB, kết hợp Ghidra MCP).
- **Cẩm nang Xử lý Sự cố theo Engine (Unity IL2CPP/Mono, Godot 3/4, UE4/5, Native C++, Java)**: Đọc [references/engine-modding-playbooks.md](./references/engine-modding-playbooks.md) (giải mã metadata/`.pck`/`.pak`, auto-detect đường dẫn công cụ thay vì hardcode ổ đĩa).
