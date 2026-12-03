---
name: reverse-engineer-anything
description: Reverse engineer native, managed, Electron/JavaScript, packaged, firmware, Android, UnityFS, and browser targets with REA v7.0.0, and build agent environments (AgentEnv bundles) of web and Linux desktop applications. Use shipped-artifact or requested runtime evidence to explain features, compare versions, decompile code, or guide a reconstruction. Skip REA for ordinary source-repository architecture analysis.
metadata:
  version: "7.0.0"
---

# REA — Reverse Engineer Anything (v7.0.0)

Use REA when a claim depends on a shipped binary or package, decompilation, requested runtime evidence, or comparison with behavior not established by available source. For ordinary analysis of a complete source repository, use normal repository tools and do not run REA readiness or provider commands.

> **Instruction for Reference & Guide Resolution**:
> All supporting reference manuals (`references/*.md` — 8 files), deep format/provider guides (`guides/*.md` — 154 technical docs + `README_vi.md`), and bridge/hook resources (`resources/`) are bundled directly inside this skill's directory. Resolve paths relative to this skill's directory and read them using `read_file`. Never hardcode external URLs or fixed drive letters.

## 0. Tier-0 CLI Fast-Path (`leanrea` Rule — Check Before Loading REA MCP)

Before starting/connecting the REA MCP server (207 tools) — or whenever REA MCP is absent — run a **1-call local CLI fast-path** on a copy under `$env:TEMP\re\<name>` (`scratch/re/<name>`), keeping inline output `<= 8.8 KB`:
- **Rules**: Always search extracted trees with `rg -uu` (bundlers hide code in `.webpack/`, `.vite/`), slice minified files (`rg -uu -o ".{0,200}NEEDLE.{0,200}"`), batch probes with `--- NAME` markers, and diff version inventories (`dumpbin /exports`, `ilspycmd`, `go version -m`, `nm`) before diffing code.
- **Fast CLI moves**: PE (`diec`, `dumpbin /exports /imports`, `rabin2 -I/-E/-i`, `llvm-objdump`), .NET/Mono (`ilspycmd -p -o`), Electron (`npx -y @electron/asar extract` + `rg -uu` + `@electron/fuses`), APK/Flutter (`jadx`, `apktool --no-src`, `blutter` + `f5 f5 dc dc` +20 snapshot hash), Hermes (`c6 1f bc 03` $\rightarrow$ `hermes-dec`), Go (`go version -m`), Rust (`cargo audit bin`), WASM (`wasm-objdump`/`wasm-decompile`), SQLite (copy DB + `-wal`, `sqlite3 ... ".schema"`).
- **Escalate to REA MCP only when needed**: stripped native C/C++ decompilation (`open_binary`), UnityFS v6–8 / UEFI / NVRAM / firmware containers, R8 Android tracing, or Evidence Format 2 cross-artifact comparisons.

## Connect only when needed

Installing this skill supplies instructions; it does not register the REA MCP server, install analysis engines, or add tools to an already-running agent.

If REA tools are available and their registration is not known to be stale, proceed directly to the target. Use the connected server's actual tool list and input schemas; keep complete inline Evidence when the server does not advertise retained references.

If tools are absent, a call is blocked, or a required provider is unavailable, read `references/connection-and-recovery.md` via `read_file`. Follow its deadline distinction and recovery ladder before retrying, restarting, or repairing.

1. **Diagnose (read-only)**: On Windows PowerShell, invoke:
   `npx.cmd -y rea-agents@7.0.0 doctor --client antigravity --json`
   (REA v7.0.0 natively separates Antigravity's `~/.gemini/config/` from Gemini CLI and reads both user-level `%USERPROFILE%\.gemini\config\mcp_config.json` and workspace-level `<workspace>\.agents\mcp_config.json`.)
2. **Repair or add workspace MCP registration**:
   - Dry-run user-level repair (preserving this customized skill folder):
     `npx.cmd -y rea-agents@7.0.0 setup --client antigravity --skill=false --dry-run --json`
   - Workspace-scoped MCP registration for Antigravity:
     `npx.cmd -y rea-agents@7.0.0 mcp add --no-global --agent antigravity`
   - Obtain user approval before writing config or installing Hopper, then restart/reconnect Antigravity.
3. **Important v7.0.0 Runtime & Breaking Changes**:
   - **Evidence Format 2**: Pre-6.10 bundles/snapshots are incompatible (`subject.identity` replaces legacy fields). Recreate snapshots on v7.0.0.
   - **Auto-Summary Delivery (32 KiB)**: Omitting `detail` on tools supporting `detail` can automatically return a summary with `parent_evidence_id` when output exceeds 32 KiB. Pass `detail: "complete"` (CLI `--detail complete`) only when inline full records are required.
   - **MCP Schema Profile**: `REA_MCP_INPUT_SCHEMA_PROFILE=full` is removed; use `compact` (default). Output schema defaults to `off` (optional `compact`).
   - **CLI & Path Discipline**: All CLI options are strictly kebab-case (`--max-rows`, `--dry-run`); MCP calls for `inspect_pcap_capture`, `start_gdb_session`, `start_rizin_debug_session`, `load_frida_script`, and `instrument_with_frida` require absolute local paths. Use `rea mcp` (not `rea <cmd> --mcp`).
   - **Error Contracts**: Read `details.failure_kind`, `details.limit`/`details.refusal`, and top-level `retry` for structured recovery.
   - **Engine Baselines**: Ghidra requires `>= 12.2` with JDK 25+; IDA `"protocol": "legacy"` (ida-pro-mcp 1.4) is removed and `procedure_callers` is unavailable on all IDA profiles.

Concrete CLI fallback (no MCP or native engine required for static JS/ASAR):

```powershell
npx.cmd -y rea-agents@7.0.0 analyze-javascript-application "<target-app-path>" --json
```

## Route the target first

Choose the first tool from the target supplied. Use `open_binary` for active-target native or archive workflows; target-free tools take an explicit path or endpoint directly.

- **ASAR or extracted JavaScript/Electron tree**: `analyze_javascript_application` (`semantic_analysis: "structure-only"` when semantic effects are unneeded; `references/javascript-applications.md`). Check Electron fuses with `inspect_electron_fuses` before inspector attach.
- **Archive/package inventories & standalone bundles** (ZIP/APK/IPA/MSIX/AppX, DMG, tar, ISO 9660, Godot PCK, PyInstaller, **UnityFS v6–8 AssetBundles**, **Bun `--compile`**, **Deno `deno compile`**, **.NET single-file**): `open_binary` + `inspect_artifact` (`detail: "summary"`), or `compare_artifacts` to diff two release directories directly. See `guides/unityfs.md`, `guides/bun-standalone.md`, `guides/deno-standalone.md`, `guides/dotnet-bundles.md`, `guides/python-packaged-applications.md`.
- **Shipped app & package metadata**:
  - macOS `.pkg`, Debian `.deb`, VS Code `.vsix`, NuGet `.nupkg`, Maven/Gradle, OCI image layout: `inspect_deb_package`, `inspect_vsix_package`, `inspect_nuget_nupkg`, `inspect_maven_gradle_metadata`, `inspect_oci_image_layout`, `open_bundle_resources`.
  - Release exposure audit: `audit_release_exposure` (`guides/release-exposure.md`).
- **Firmware & Embedded (Offline)**:
  - **UEFI PI/FFS & NVRAM** (AMI NVAR + TianoCore EDK2/OVMF): `inspect_uefi_firmware`, `inspect_uefi_nvram`, `extract_uefi_firmware` (no Binwalk/Unblob required).
  - **Vector tables & firmware containers**: `inspect_firmware_vector_table` (ARM M-profile & RISC-V), `inspect_artifact` for FIT/uImage/ESP32 (`0xE9`)/ESP-NVS/Apple Image4/Qualcomm MBN/UBI/bFLT/UF2/DfuSe/Intel HEX/Android sparse, boot, OTA, vbmeta, DTBO.
  - External Linux carving: `inspect_firmware_regions` / `extract_firmware` (Binwalk 3.1.x / Unblob 26.6.x). Consult `guides/firmware-analysis.md` and `guides/firmware-vector-tables.md`.
- **Android APK/ZIP/AAB**: `inspect_apk_signature`, `inspect_android_package` (summary returns counts; page `components`/`android-class` views), `search_android_classes` (default limit 256), `inspect_android_class`, `inspect_android_method`, `trace_android_references`. See `references/android-applications.md`.
- **Managed .NET / NativeAOT / Unity IL2CPP**: `inspect_managed_artifact`, `inspect_managed_members`, `inspect_il2cpp_metadata` (supports v24–v39 & v108; pass matching `binary_path` for addresses), Ghidra NativeAOT (`guides/ghidra-nativeaot.md`).
- **Binary Hardening, YARA & Static Binary Tables**:
  - `inspect_binary_hardening` (ELF/PE/Mach-O mitigations), `inspect_yara_matches` (caller-supplied YARA rules).
  - PE: `inspect_pe_imports`, `inspect_pe_certificates`, `inspect_pe_load_config`, `inspect_pe_resources`, `inspect_native_exports` (bounded file reads + PE overlays/x64 unwind ranges).
  - ELF / DWARF / Kernel / Crashes: `inspect_binary_layout`, `inspect_elf_notes`, `inspect_elf_dependencies`, `inspect_elf_debug_link`, `inspect_elf_unwind_ranges`, `inspect_dwarf_units`, `inspect_native_initializers`, `inspect_kernel_module`, `inspect_kernel_build_config`, `inspect_recorded_crash`.
  - Mach-O / Apple: `inspect_macho`, `inspect_apple_ips`, `open_bundle_resources`.
  - Go / Rust / Python `.pyc` (up to 3.15) / Erlang BEAM / WASM / EVM / GPU / AI Models / SQLite / Windows `.lnk` / Console ROMs (N64, NDS, Mega Drive, Switch NSO/NRO) / Audit Logs (K8s, auditd, journald, utmp): use dedicated `inspect_*` target-free tools (`guides/index.md`).
- **Network & Runtime Observation / AgentEnv**:
  - Offline captures: `inspect_web_network_capture` (`.har`/`.saz`/mitmproxy/`qlog`), `inspect_pcap_capture`, `inspect_packet_capture`, `decode_signal_recording`.
  - Browser / Electron / Desktop AgentEnv: `list_browser_targets`, `list_electron_targets`, `capture_browser_scenario`, `export_environment_bundle`, and Linux desktop build computers (`references/environments.md`, `references/desktop-build.md`).
  - Native runtime (Frida / GDB / LLDB / Rizin): `references/runtime-observation.md`.
- **Deep Native Decompilation (`open_binary`)**:
  - **Ghidra** (`>= 12.2`, JDK 25+): supports function signature & struct/typedef edits in owned project checkpoints (Windows P0 remains read-only), raw 8051, ARM M-profile load address, RISC-V `ilp32f`, MIPS32 without section tables.
  - **IDA** (`provider_id: "ida"`):
    - `"protocol": "hexrays"` (official Hex-Rays IDA MCP, headless stdio — **only profile accepting existing `.idb`/`.i64`** on a private read-only copy).
    - Headless database supervisor (`mrexodia/ida-pro-mcp` 2.x).
    - Attached GUI (`"protocol": "native"` via `ida-free-mcp`; pass original binary, never `.idb`).
    - Legacy 1.4 protocol is removed; consult `guides/ida-provider.md`.
  - **Kuna** (`provider_id: "kuna"`, recommended `1.1000`): Linux/macOS only (Windows host refused), supports ELF, thin Mach-O, and **x86-64 PE/COFF**, plus `KUNA_SPECS`/`SLEIGHHOME`. Consult `guides/kuna-provider.md`.

If the user says only "my app" without a clear path or artifact, ask which app before searching. Never choose an example app on the user's behalf.

## Work summary-first & Evidence provenance

- Default to `detail: "summary"` and page retained records via `inspect_analysis_view` using `normalized_result.parent_evidence_id`.
- Pass retained references into `compare_functions`, `match_native_functions`, `build_call_path`, and `compare_web_captures` instead of re-inlining large payloads.
- If `get_evidence_bundle` is needed to locate an unknown parent ID, query with `detail: "summary"` and exact filters.
- Always separate **Observed**, **Inferred**, and **Unknown** facts, cite exact `evidence_id` values, and never imply static analysis observed runtime execution.

## Read only the relevant reference or guide

- **8 Core Reference Manuals (`references/`)**:
  - `native-and-artifacts.md` — Native binaries, managed assemblies, archives, UnityFS, firmware, PE/ELF/Mach-O, extraction, Ghidra checkpoints.
  - `javascript-applications.md` — ASARs, JS/Electron graphs, module paging, feature tracing, version diffing.
  - `android-applications.md` — APK manifest, classes, methods, R8 mappings, JADX setup.
  - `runtime-observation.md` — Frida/GDB/LLDB/Rizin, browser/Electron CDP, Fiddler `.saz`/`.har`.
  - `evidence-workflows.md` — Evidence Format 2 paging, comparisons, projections, verification.
  - `environments.md` — Web & desktop `AgentEnv` bundles and task assertions.
  - `desktop-build.md` — Building and witnessing Linux desktop app environments via build computers.
  - `connection-and-recovery.md` — MCP/CLI troubleshooting, deadlines, `rea doctor`/`setup`/`mcp add`.
- **154 Technical Guides (`guides/`)** + `guides/README_vi.md`.
- **Bridges & Hooks (`resources/`)**: `resources/bridge/` (Ghidra, Hex-Rays IDA, JADX, NativeAOT, Hopper, Cutter, LLDB, Mitmproxy, Pwndbg, Pwntools, AgentEnv), `resources/hooks/` (Electron active hooks).

## Finish the task

Explain findings clearly and tie every claim to Evidence IDs. Close opened native sessions with `close_binary` when done. To checkpoint and clear in-memory session Evidence, use `reset_investigation` with `save_path`.
