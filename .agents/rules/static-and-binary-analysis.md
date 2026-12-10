---
trigger: model_decision
description: "Static binary/package/artifact triage via Zword MCP/CLI & Tier-0 CLI (PE/ELF/Mach-O/APK/asar/UnityFS/IL2CPP/Firmware)."
---

# static-and-binary-analysis.md — Static Binary, Package & Artifact Rules

## 1. TARGET ROUTING & EXECUTION-FREE STATIC ANALYSIS
0. **Tier-0 CLI & Zword Fast-Path (Primary Agent Static RE)**:
   - Work on a copy under `$env:TEMP\re\<name>` (or `C:\Users\ACER\zword\samples` / `D:\Modding` for `zword-mcp` `--import-root`).
   - **Cheap CLI inventory first** (`diec`, `dumpbin`/`rabin2`/`llvm-objdump`, `ilspycmd`, `@electron/asar` + `rg -uu`, `jadx`/`apktool`/`blutter`, `go version -m`, `cargo audit bin`, `sqlite3` on copy + `-wal`) in ONE batched `pwsh` call capped at `<= 8.8 KB`. Never dump full minified/disassembly files (`rg -uu -o` slice instead).
   - **Primary Static Decompiler = Zword (`zword-mcp` / `zword.exe`)**: For native PE/ELF/Mach-O, `.NET` CIL, Android DEX/APK, JVM, WASM, Apple dyldcache/kernelcache/IPSW, C++ vtables (`read_class`), Go/Rust/Swift demangling, or whole-binary sweeps — call `zword-mcp` direct tools (`inspect_artifact`, `find_string`, `find_function`, `function_at`, `decompile` with `compact_evidence: true`, `xrefs`, `callers`/`callees`, `caller_args`, `search_instructions`, `search_constants`, `instructions_at`, `emulate_function`) or `discover_tools` -> `invoke_tool`/`invoke_read_tool`.
   - Escalate to REA specialized inspectors or user-opened **Ghidra GUI** only for unsupported exotic ISAs (raw 8051/m68k), custom packers, UnityFS/UEFI-specific parsers, or human interactive graph/struct editing.
1. **Route by Artifact Format First**:
   - **Target-Free Static Inspectors** (do NOT call `open_binary` first):
     - JavaScript / Electron tree or `.asar`: `analyze_javascript_application` (`semantic_analysis: "structure-only"` when only module graph is needed), `inspect_electron_fuses`, `audit_release_exposure`.
     - Android APK/ZIP/AAB code & signing: `inspect_apk_signature`, `inspect_android_package`, `search_android_classes`, `inspect_android_class`, `inspect_android_method`, `trace_android_references`.
     - Managed .NET PE/CLI & Unity IL2CPP: `inspect_managed_artifact`, `inspect_managed_members`, `inspect_il2cpp_metadata` (`global-metadata.dat` + optional `binary_path`).
     - Firmware & UEFI offline: `inspect_uefi_firmware`, `inspect_uefi_nvram`, `inspect_firmware_vector_table` (ARM M-profile / RISC-V).
     - Binary hardening & YARA: `inspect_binary_hardening` (ELF/PE/Mach-O), `inspect_yara_matches` (caller-supplied YARA rules).
     - PE static tables (bounded reads): `inspect_pe_imports`, `inspect_pe_certificates`, `inspect_pe_load_config`, `inspect_pe_resources`, `inspect_native_exports`.
     - ELF / DWARF / Kernel / Crashes (bounded reads): `inspect_binary_layout`, `inspect_elf_notes`, `inspect_elf_dependencies`, `inspect_elf_debug_link`, `inspect_elf_unwind_ranges`, `inspect_dwarf_units`, `inspect_native_initializers`, `inspect_kernel_module`, `inspect_kernel_build_config`, `inspect_recorded_crash`.
     - Packages, runtimes & artifacts: `inspect_deb_package`, `inspect_vsix_package`, `inspect_nuget_nupkg`, `inspect_maven_gradle_metadata`, `inspect_oci_image_layout`, `inspect_windows_shortcut`, `inspect_go_binary`, `inspect_rust_binary`, `inspect_python_pyc`, `inspect_erlang_beam`, `inspect_wasm_artifact`, `inspect_evm_interface`, `inspect_gpu_code_objects`, `inspect_model_artifact`, `inspect_sqlite_database`.
     - Network & signal recordings: `inspect_web_network_capture` (`.har`/`.saz`/`qlog`), `inspect_pcap_capture`, `inspect_packet_capture`, `decode_signal_recording`.
   - **Session-Bound Targets** (call `open_binary` first, close with `close_binary` when done):
     - Native executables/libraries (PE, ELF, Mach-O, .NET/DEX/JVM/WASM, Apple firmware/dyldcache) -> **Zword MCP** (`decompile` with `compact_evidence: true`, `xrefs`, `read_class`, `instructions_at`, `start_sweep`). Reserve **Ghidra GUI** (user-opened) or IDA/Hopper only for exotic SLEIGH ISAs (raw 8051/m68k) or manual interactive struct/graph work.
     - Archive/package member inventories (`.zip`, `.apk`, `.ipa`, `.msix`, `.dmg`, `.tar`, ISO 9660, **UnityFS v6–8 AssetBundles**, Godot `.pck`, PyInstaller, **Bun `--compile`**, **Deno `deno compile`**, **.NET single-file**, FIT/uImage/UBI/Image4/MBN/DTBO) via `inspect_artifact` / `extract_artifact` / `compare_artifacts`.
2. **Preserve Identity & Coordinates (Evidence Format 2)**:
   - Always preserve artifact `subject.identity` (SHA-256 digests), virtual addresses (VA), relative virtual addresses (RVA), file offsets (`address_to_file_offset`), and section/segment boundaries.
   - Distinguish initialized static analysis memory (`read_bytes`) from raw file bytes and runtime memory.
3. **Read-Only Store & Evidence Discipline**:
   - **Zword** never mutates original target binaries; every decompilation/disassembly answer can cite original raw bytes (`compact_evidence: true` / `control_evidence: true` / `instruction_limit`). Always distinguish `verified` byte-backed facts from heuristic type/struct inferences.
   - Pass `binary_id` (from `resolved_input`) instead of `path` for repeated read-only calls (`read_decompilation`, `instructions_at`, `read_artifact_bytes`) on large binaries to avoid re-hashing. For binaries outside `--import-root`, copy to `C:\Users\ACER\zword\samples` or invoke `zword.exe --store "%LOCALAPPDATA%\zword\store"`.
