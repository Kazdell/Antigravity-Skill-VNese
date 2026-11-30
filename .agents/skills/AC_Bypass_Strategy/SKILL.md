---
name: AC_Bypass_Strategy
description: Single Source of Truth for Anti-Cheat identification, Track (A/B/C/D) and Stealth Level (L1-L7) selection, modern stealth memory access (Indirect Syscall, Kernel/HVCI, DMA), Behavioral Evasion, and Anti-Pasta Freshness Gate. Load after AC identification in /mod-plan (§3) or /mod-master (Pha 1).
---

# ANTI-CHEAT BYPASS & STEALTH MEMORY STRATEGY — Unified Playbook

> **Khi nào load skill này**: Sau khi [`/mod-plan`](../mod-plan/SKILL.md) (§3) hoặc [`/mod-master`](../mod-master/SKILL.md) (Pha 1) xác định được AC system của game.
> **Single Source of Truth**: Tài liệu này đã hợp nhất và thay thế hoàn toàn `Memory_Access_Stealth_Bypass`.
> **Liên kết tiếp theo**: Chốt Track (A/B/C/D) + Level (L1–L7) xong chuyển sang [`/mod-dump`](../mod-dump/SKILL.md) -> [`/mod-create`](../mod-create/SKILL.md) -> [`/mod-test`](../mod-test/SKILL.md).

## 0. AC 3-Layer Architecture

```text
Ring 0 (Kernel)      → AC Kernel Driver  — ObRegisterCallbacks handle stripping, stack walks, HVCI/driver audits, NMI/APC checks
Ring 3 In-Game DLL   → AC DLL in process — .text/VMT integrity checks, thread start-address checks, signature/heuristic scans
Ring 3 External Proc → AC Monitor        — Process/window/module enumeration, overlay & input-flag audits
```

---

## STEP 1 — AC IDENTIFICATION (Input từ mod-plan §3)

### Binary Fingerprinting Table

| AC System | Process Files | Kernel Driver | Used In |
|---|---|---|---|
| **EasyAntiCheat** | `EasyAntiCheat.exe` (Ring3), `EasyAntiCheat_Setup.exe` | `EasyAntiCheat.sys` (Ring0) | Fortnite, Apex Legends, Rust |
| **BattlEye** | `BEService.exe`, `BEClient.dll` (in game dir) | `BEDrv.sys` (Ring0) | PUBG, Rainbow Six Siege, DayZ |
| **Vanguard** | `vgtray.exe` (boot-start) | `vgk.sys` (Ring0, boot) | Valorant |
| **nProtect GameGuard** | `GameMon.des`, `GameGuard.des` | `npggsvc.sys` | MapleStory, Lineage |
| **VAC (Valve)** | Embedded in `steamclient.dll` | None (Ring3 only) | CS2, TF2, Dota2 |
| **FairFight** | Server-side only | None | Battlefield series |
| **Custom / None** | No known AC binary detected | None | Single-player, indie |

### Launch Sequence (EAC Example — Most Common):
```
Game Launcher
  → Verify EAC installation
  → EasyAntiCheat.exe service starts (Ring 3)
  → EasyAntiCheat.sys kernel driver loads (Ring 0)  ← BEFORE game launches
  → Game process spawns under EAC supervision
```
> **Critical**: Kernel driver loads BEFORE game. Cannot patch at runtime after game is up.

---

## STEP 2 — TRACK SELECTION (Decision Gate)

```
Is game source recoverable? (Godot .pck / Java JAR / Unity Mono .dll)
├── YES → TRACK C (Source Patch) — no memory needed, safest ───────────→ STOP
└── NO  → continue ↓

Game type?
├── Single-player / No AC → TRACK A or B (either fine) → go to Step 3
├── Multiplayer + VAC / Custom (Ring3 only) → TRACK A → go to Step 3
└── Multiplayer + Kernel AC (EAC/BE/Vanguard) → TRACK B or D → go to Step 3
```

---

## STEP 3 — STEALTH LEVEL SELECTION

### The 7-Level Escalation Ladder

| Level | Technique | Detection Vectors ❌ | Use When |
|---|---|---|---|
| **L1** | Direct `OpenProcess` + RPM/WPM | Handle, API Hook, Thread ctx, Privilege | No AC / offline |
| **L2** | Handle Hijacking (from lsass/csrss) | Handle, API Hook, Thread ctx, Privilege | Low-medium AC |
| **L3** | NamedPipe IPC | Handle, API Hook, Thread ctx, Privilege | Medium AC |
| **L4** | FileMapping + `CloseHandle` trick | Handle, API Hook, Thread ctx, Privilege | Medium AC |
| **L5** | Direct Syscall (bypass user-mode hooks) | Thread ctx ❌, Privilege ❌ | High AC |
| **L6** | Kernel Driver DKOM (no handle) | ✅ All resolved | EAC/BE/Vanguard |
| **L7** | DMA Hardware (external PC) | ✅ All resolved + no code on host | Maximum stealth |

### Recommended Level per AC:

| AC | Recommended Level | Rationale |
|---|---|---|
| None / Custom | L1 | RPM/WPM is sufficient |
| VAC | L1–L2 | Ring3 only, handle audit is limited |
| FairFight | L1 (+ Behavioral evasion) | Server-side only, no memory scan |
| EasyAntiCheat | **L5–L6** | Hooks lsass.exe, strips HANDLE via DKOM |
| BattlEye | **L5–L6** | Kernel callbacks, handle audit |
| Vanguard | **L6–L7** | Boot-level driver, most aggressive |

---

## STEP 4 — BYPASS TECHNIQUES (by Level)

### L1 — Basic External (OpenProcess)
```cpp
// Minimum required permissions only
HANDLE hProcess = OpenProcess(
    PROCESS_VM_READ | PROCESS_VM_WRITE | PROCESS_VM_OPERATION,
    FALSE, processId
);
// Always VirtualQueryEx before RPM/WPM to avoid 0xC0000005
```

### L2 — Handle Hijacking
```
Target: lsass.exe or csrss.exe (whitelisted by AC)
Method: Inject attacker DLL into lsass → DuplicateHandle to cheat process
Tool:   niemand-sec/AntiCheat-Testing-Framework (HandleHijackingDLL)
```

### L3 — NamedPipe IPC
```
Attacker DLL (in lsass) creates NamedPipe: \Device\NamedPipe\{random-GUID}
CHEATS.exe connects via pipe → receives duplicated handle
Disadvantage: new HANDLEs visible, suspicious thread context
```

### L4 — FileMapping (Handleless Shared Memory)
```
Key: "File mapping object does not close until all references released"
1. Create FileMapping in lsass context
2. CloseHandle (removes from handle table) WITHOUT UnmapViewOfFile
3. Memory stays mapped → cheat reads/writes via shared address
4. Use manual spinlocks (NOT mutex/semaphores — those create traceable HANDLEs)
5. Optional: delay execution via spinlock to avoid scan timing
```

### L5 — Indirect Syscall (Replaces Legacy Direct Syscall)
> **Why Direct Syscalls are outdated**: Executing a raw `syscall` instruction inside your own `.text` section fails modern **Kernel Instrumentation Callbacks** and **Call-Stack Walks** (`RIP` does not originate inside signed `ntdll.dll`).

```nasm
; Resolution flow (x64 Windows):
; 1. Parse clean ntdll.dll Export Table -> extract dynamic SSN for NtReadVirtualMemory
; 2. Locate a legitimate `syscall; ret` (0F 05 C3) gadget inside loaded ntdll.dll
; 3. Preserve Windows x64 ABI (RCX -> R10) and jump into ntdll's gadget:

IndirectSyscall PROC
  mov r10, rcx                         ; Windows x64 syscall ABI
  mov eax, g_CurrentSSN                ; Dynamically resolved SSN
  jmp qword ptr [g_NtdllSyscallGadget] ; RIP returns inside signed ntdll.dll
IndirectSyscall ENDP
```

### L6 — Kernel Mode & HVCI / Vulnerable Driver Blocklist Reality Check
```text
Kernel AC drivers strip handle rights via ObRegisterCallbacks in Ring 0.
Bypassing the handle table requires kernel memory access (MmCopyVirtualMemory or CR3 physical page-table walking).

Modern Windows 10/11 Constraints:
- HVCI (Memory Integrity) & Microsoft Vulnerable Driver Blocklist:
  Legacy public BYOVD drivers (e.g. old GIGABYTE/Razer/Intel drivers) are hard-blocked by Windows
  and immediately flagged by EAC/BE/Vanguard. NEVER hardcode or reuse public tutorial BYOVD drivers.
- Always check target OS HVCI & blocklist status and test exclusively in an isolated VM.
- Stability: Verify KeGetCurrentIrql() == PASSIVE_LEVEL and target _EPROCESS liveness before R/W to avoid BSOD.
```

### L7 — DMA Hardware
```text
PCIe FPGA card on secondary PC reads host physical RAM directly via PCIe bus (zero code on host CPU).
Modern Detection Caveat: Modern ACs (Vanguard/EAC) audit PCIe config space, BAR sizes, firmware
signatures, and enforce IOMMU / VT-d. Generic public DMA firmware is routinely detected.
```

---

## STEP 5 — HOOKING & MODERN DETECTION CAVEATS

### Hook Type Decision:
```text
Need to run code inside game process?
├── No AC / Single-player → MinHook Inline Detour or VMT Hook (focus on Zero-Lookup Performance)
├── Medium AC             → VMT Hook (avoids .text hash scan) or clean Manual Map
└── High / Kernel AC      → Requires clean memory backing, no RWX pages, valid call-stack context
```

### Modern Detection Vector Caveats (Merged from Stealth Memory Reference):
| Vector | Modern AC Check | Mitigation / Reality |
|---|---|---|
| **Whitelisted DLL Code Caves** | Modern EAC/BE hash-verify `.text` of `gameoverlayrenderer64.dll` (Steam) & `graphics-hook64.dll` (OBS) | **Outdated as a free bypass** — do not assume 3rd-party DLL caves are unmonitored. |
| **Overlay Windows** | Scans topmost transparent windows; calls `GetWindowDisplayAffinity` to flag `WDA_EXCLUDEFROMCAPTURE` | Fine for Single-player/VAC; treat as audited heuristic on Kernel AC. |
| **PEB Unlinking** | Unlinking from `PEB.Ldr` does not hide unbacked executable memory (VAD / stack walk) | Avoid leaving `PAGE_EXECUTE_READWRITE` pages; maintain clean memory backing. |
| **Simulated Input** | `WH_MOUSE_LL` checks `LLMHF_INJECTED` from `SendInput` / `mouse_event` | Prefer engine-internal view-angle writes (smoothed) or hardware input on AC targets. |
| **Thread Context** | NMI / call-stack walk catches threads executing outside signed modules | Avoid `CreateRemoteThread`; prefer synchronous hook execution contexts. |

---

## STEP 5.5 — ANTI-PASTA & DETECTION FRESHNESS GATE (Community Intel Hygiene)

When consulting community threads (UnknownCheats, GitHub reversal repos via `search_web` or optional MCP):
1. **Freshness Check**: Check post date and read the **latest replies** on the thread. If recent replies report `Detected`, `Patched`, `DT`, or `BSOD on Win11`, **reject immediately**.
2. **Extract Principles, Not Public Pasta**: Never copy-paste public drivers, injectors, or hook signatures verbatim into an AC-protected target (AC vendors ingest public forum signatures within days).
3. **Evidence Labeling**: Every forum offset, struct, or bypass claim stays **`Inferred`** until independently verified (**`Observed`**) on the actual target binary/environment.

---

## STEP 6 — BEHAVIORAL EVASION (Server-Side & ML Detection)

> ⚠️ Memory/Handle bypasses (L1-L7) do NOT defeat behavioral analysis.
> Behavioral AC runs server-side or in game logic — no kernel driver helps here.

### What AC's Behavioral Analysis Detects:
- **Aimbot**: inhuman mouse speed, 0ms reaction time, 100% headshot rate
- **Speed hack**: position delta impossible vs game physics tick
- **Wallhack**: pre-aiming before enemy visible (predictive targeting)
- **Statistical anomalies**: kill/death ratio outlier, playtime vs rank mismatch

### Evasion Strategies:
```
1. HUMANIZE movement:
   - Add artificial delay (50-150ms reaction time, not 0ms)
   - Use Bezier/spline curves for aim movement (not instant snap)
   - Introduce random jitter/imprecision (5-10% miss rate on purpose)

2. CAP performance:
   - Never exceed human-possible thresholds
   - Headshot rate: cap at ~40-50% (human pro players)
   - KDA: keep within ±3 sigma of server average

3. TIMING:
   - Avoid activating features immediately on game launch
     (AC scans hardest in first 2-3 minutes)
   - Gradual feature activation

4. SERVER-SIDE SCOPE:
   - Identify which stats are server-validated (position, HP, resources)
   - Only modify LOCAL DISPLAY values if server validates the real ones
   - FairFight-style AC: CANNOT cheat stats, only visual/local things
```

---

## STEP 7 — TIMING-BASED EVASION (Periodic Scan Windows)

> AC scans are PERIODIC, not continuous (CPU/memory overhead constraint).

```
Strategy:
1. Write modified value → immediately revert to original
2. Time the revert BEFORE next scan cycle
3. Use spinlock delay (FileMapping pattern) to coordinate timing

Pattern:
  write_cheat_value()
  sleep(scan_period_estimate - margin)  // e.g., 50ms if scan is every 100ms
  revert_to_original()

Note: scan frequency varies by AC — EAC is more aggressive than VAC
```

---

## STEP 8 — PROCESS CAMOUFLAGE

AC has False Positive tolerance — tools resembling legitimate software are less flagged.

```
DO:
  ✓ Name process: SystemInformer.exe, DebugView.exe, Wireshark-style names
  ✓ Window title: make it look like a system tool
  ✓ DLL imports: match legitimate debug tool import patterns
  ✓ Delay activation: wait 3-5 min after game launch before activating

DON'T:
  ✗ Name: cheat.exe, hack.dll, trainer.exe
  ✗ Activate immediately on game launch (highest scan intensity)
  ✗ Use PROCESS_ALL_ACCESS (massive red flag)
  ✗ Create obvious NamedPipe GUIDs (use random UUIDs)
```

---

## QUICK REFERENCE — Strategy by Game Type

| Game | AC | Track | Level | Special Notes |
|---|---|---|---|---|
| Single-player (any) | None | A or B | L1 | No stealth needed |
| CS2 | VAC | A | L1-L2 | Ring3 only, relatively easy |
| Rust / Apex Legends | EAC | B | L5-L6 | DKOM required for full bypass |
| PUBG | BattlEye | B | L5-L6 | Similar to EAC |
| Valorant | Vanguard | D | L6-L7 | Boot driver, most aggressive |
| Battlefield | FairFight | A + Behavioral | L1 | Server-side only — behavioral evasion critical |
| **Godot (single-player)** | **None** | **C** | **—** | **GDRE Tools → decompile .pck → patch .gd → place next to .exe** |
| Unnamed Space Idle | None (Java) | C | — | Source patch (Javassist), no memory needed |

> **→ Sau khi chọn Track + Stealth Level từ bảng này: chuyển sang `/mod-create` để implement.**
> Nhớ load skill tương ứng theo Track (xem `/mod-create` §Track B/A/C để biết skill nào cần load).

---

## REFERENCES

```
niemand-sec/ReClass.NET-DriverReader     — Kernel driver reader plugin
niemand-sec/AntiCheat-Testing-Framework  — Testing framework with:
  ├── HandleHijackingDLL / HandleHijackingMaster
  ├── DriverDisabler + Synapse exploit (Razer BYOVD)
  ├── NamePipes and FileMapping implementations
  ├── WinApi Hooking Bypass & Lua Hooking
  └── Handle Elevation and External Driver

Sources:
  - "Anti-Cheat Techniques and Bypasses" (niemand-sec, Black Hat)
  - "Educational Guide: Understanding Anti-Cheat Systems and Analysis"
```
