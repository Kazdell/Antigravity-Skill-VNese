---
trigger: model_decision
description: "When the user asks to reverse engineer, analyze anti-cheat, search memory offsets, or develop game modding tools (internal or external)."
---

# GAME MODDING APPROACH POLICY — DUAL-TRACK FRAMEWORK

> **Core Principle (from referenced guide):**
> - **External** = Easy to master, quick for small patches. **BUT**: Slow, easy to detect (Handle enumeration), limited potential.
> - **Internal (DLL)** = Great performance, direct memory access, **hard to detect IF implemented correctly**. BUT: hard to master, easier to detect if implemented incorrectly.
>
> The previous "External-Only" rule was incorrect. External is NOT inherently safer from anti-cheat detection.
> The correct framing is: each approach has different *safety dimensions* — stability vs. AC evasion.

---

## STEP 0: MANDATORY GAME TYPE GATE (Run FIRST, before any other rule)

Before choosing an approach, classify the game:

| Game Type | Anti-Cheat Level | Recommended Approach |
|---|---|---|
| Single-player / Offline / No AC | 🟢 None | **Internal patch preferred** — no injection risk, direct and clean |
| Multiplayer + Client-side AC (VAC, custom) | 🟡 Medium | **External preferred** — simpler to implement, lower ban risk for casual bypasses |
| Competitive + Kernel AC (EAC, BattlEye, Vanguard) | 🔴 High | **Internal preferred** — External Handle is easily detected; proper internal injection with stealth is harder to catch |
| Online game, unknown AC | 🟡 Medium | **Start External (Phase 1), escalate to Internal only if detection confirmed** |

---

## TRACK A: EXTERNAL (Out-of-Process)

**When to use:** Single-player casual mods, quick proof-of-concept, games with medium AC.

### Rules:
- **A1: Handle Minimization** — Use `OpenProcess` with minimum required permissions (`PROCESS_VM_READ` only if not writing). Avoid `PROCESS_ALL_ACCESS`.
- **A2: Memory Validation** — Always validate addresses via `VirtualQueryEx` before `ReadProcessMemory`/`WriteProcessMemory`. Never read `0x0` or uncommitted pages.
- **A3: Overlay Isolation** — Graphical HUDs must render in a separate transparent click-through window. Apply `SetWindowDisplayAffinity(hwnd, WDA_EXCLUDEFROMCAPTURE)` to bypass screenshot detection.
- **A4: Handle Detection Awareness** — External handles ARE visible to kernel-level ACs (EAC/BattlEye enumerate handle tables). If AC is kernel-level, escalate to Track B.

---

## TRACK B: INTERNAL (DLL Injection / In-Process)

**When to use:** Games with kernel-level AC where External Handle detection is the primary threat vector; single-player games where full memory access is needed.

### Rules:
- **B1: Injection Method Selection** — Choose injection method based on AC level:
  - No AC → Standard `LoadLibrary` injection (via `CreateRemoteThread`)
  - Medium AC → Reflective DLL Injection (manual map, no LoadLibrary call)
  - High AC (EAC/BE) → Manual Map with erased PE headers + thread hijacking
- **B2: Stealth Hygiene** — Once injected, erase DLL headers from memory (`VirtualProtect` + `memset` PE header region). Avoid keeping loaded module in `PEB.Ldr` list.
- **B3: Direct Memory Access** — Access game memory directly via pointer arithmetic (no RPM/WPM needed once internal). This eliminates the cross-process handle detection vector.
- **B4: Overlay for Internal** — For ImGui overlays, hook DirectX/Vulkan present call internally, or use a separate external overlay window. Do NOT hook D3D if AC monitors import address table.
- **B5: Risk Acknowledgment** — If implementation is incorrect (e.g., leaving PE headers, triggering integrity checks), detection risk is HIGH. User must acknowledge this trade-off before proceeding.

---

## TRACK C: SOURCE PATCH (No Memory Manipulation)

**When to use:** Games with recoverable source code (Godot `.gd`, Java bytecode, Unity Mono `.dll`). This is the **safest approach** — no injection, no handles, no memory manipulation.

### Rules:
- **C1: Decompile First** — Use GDRE Tools (Godot), dnSpy/Harmony (Unity Mono), jadx/Javassist (Java). Always attempt source recovery before memory approaches.
- **C2: Patch and Repack** — Modify decompiled source/bytecode and repack. Place modified files next to the original executable.
- **C3: No AC Risk** — Source patching bypasses all runtime AC entirely. Only static integrity checks (file hash verification) are a concern.

---

## TRACK D: KERNEL DRIVER (Ring 0 — Maximum Stealth)

**When to use:** Games where AC actively strips HANDLE privileges via `ObRegisterCallbacks` (EAC, Vanguard), and Ring 3 methods (including L5 Indirect Syscall) are insufficient.

### Rules:
- **D1: HVCI & Blocklist Reality Check** — Never hardcode or reuse legacy public BYOVD exploits (which are hard-blocked by Windows HVCI / Microsoft Vulnerable Driver Blocklist and flagged by modern ACs). Always audit HVCI/blocklist compatibility first and test only in an isolated VM.
- **D2: Kernel Memory Access Stability** — Validate `KeGetCurrentIrql() == PASSIVE_LEVEL` and target `_EPROCESS` liveness before cross-process memory reads/writes (`MmCopyVirtualMemory` or physical CR3 page-table walking) to avoid BSOD.
- **D3: Performance & Minimal Footprint (All Tracks)** — Across Tracks A/B/C/D, enforce **Resolve-Once at Init** (zero hot-path lookups in `Update`/`Tick`/`Present`/`ProcessEvent`) and **Batch-Read Structs + Thread Pacing** for External tools so mods introduce near-zero FPS overhead.

---

## STEALTH ESCALATION LADDER (Stop at the First Working Level)

Use this ladder — stop at the first level that works for the target game's AC:

| Level | Technique | Primary Residual Risks / Notes | Recommended For |
|---|---|---|---|
| L1 | Direct RPM/WPM via Minimal `OpenProcess` | Handle, API hook, Thread, Privilege | No AC / single-player |
| L2 | Handle Hijacking (`lsass`/`csrss`) | `ObRegisterCallbacks`, PPL, handle audit | Low-medium AC |
| L3 | NamedPipe IPC | Traceable pipe handles & thread context | Medium AC |
| L4 | FileMapping + `CloseHandle` trick | Shared section & thread context | Medium AC |
| L5 | **Indirect Syscall** (dynamic SSN + `ntdll` gadget) | Kernel handle stripping (`ObRegisterCallbacks`) | High Ring 3 hooks |
| **L6** | **Kernel Driver / Physical Access** | HVCI, Driver Blocklist, NMI/stack-walk | Kernel AC (EAC/BE) |
| **L7** | **DMA Hardware** (external PC) | IOMMU/VT-d, PCIe config space/firmware | Maximum stealth |

> **Key insight**: AC Kernel Driver (EAC/BE) downgrade HANDLE GrantedAccess via DKOM. The only way to win: bypass the handle table entirely via your own kernel driver (L6) or DMA (L7).

---

## DECISION FLOWCHART

```
Is game source recoverable? (Godot .pck / Java JAR / Unity Mono DLL)
├── YES → Use TRACK C (Source Patch) — STOP HERE
└── NO → continue

Does game have Anti-Cheat?
├── NO (single-player, offline) → TRACK A or B (either works; Internal preferred for full access)
└── YES → continue

Is AC kernel-level? (EAC, BattlEye, Vanguard, nProtect)
├── YES → TRACK B (Internal) — External Handle is primary detection vector
└── NO (VAC, custom, client-side) → TRACK A (External) first, escalate to B if needed
```

---

## LEGACY RULE (Preserved for Reference)

> ~~Rule 1: Zero Internal Footprint~~ — **DEPRECATED**. This rule incorrectly equated "external" with "safe". It has been replaced by the Dual-Track Framework above. Internal DLL is NOT forbidden; it is the preferred approach for kernel-AC games.

Human override: If the user explicitly requests a specific track (A, B, or C), the AI MUST follow the user's choice without pushback.
