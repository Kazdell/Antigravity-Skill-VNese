---
trigger: model_decision
description: "Static binary/package/artifact triage (PE/ELF/APK/asar/UnityFS/IL2CPP/Firmware/YARA/Ghidra/IDA)."
---

# static-and-binary-analysis.md — Static Binary, Package & Artifact Rules

## 1. TARGET ROUTING & EXECUTION-FREE STATIC ANALYSIS
0. **Tier-0 CLI Fast-Path (`leanrea` — Run Before REA/Ghidra MCP)**:
   - Work on a copy under `$env:TEMP\re\<name>`. Check magic bytes + cheapest inventory first (`diec`, `dumpbin`/`rabin2`/`llvm-objdump`, `ilspycmd`, `@electron/asar` + `rg -uu`, `jadx`/`apktool`/`blutter`, `go version -m`, `cargo audit bin`, `sqlite3` on copy + `-wal`) in ONE batched `pwsh` call capped at `<= 8.8 KB`. Never dump full minified/disassembly files (`rg -uu -o` slice instead). Escalate to REA MCP or Ghidra MCP only for stripped native pseudocode, UnityFS/UEFI, or dynamic tracing.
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
     - Native executables/libraries (PE, ELF, Mach-O, DOS MZ/COM, raw 8051/ARM M-profile firmware) for deep analysis via Ghidra (`>= 12.2`), IDA (`hexrays` / headless / `native`), Hopper, or Kuna (`1.1000`, Linux/macOS only).
     - Archive/package member inventories (`.zip`, `.apk`, `.ipa`, `.msix`, `.dmg`, `.tar`, ISO 9660, **UnityFS v6–8 AssetBundles**, Godot `.pck`, PyInstaller, **Bun `--compile`**, **Deno `deno compile`**, **.NET single-file**, FIT/uImage/UBI/Image4/MBN/DTBO) via `inspect_artifact` / `extract_artifact` / `compare_artifacts`.
2. **Preserve Identity & Coordinates (Evidence Format 2)**:
   - Always preserve artifact `subject.identity` (SHA-256 digests), virtual addresses (VA), relative virtual addresses (RVA), file offsets (`address_to_file_offset`), and section/segment boundaries.
   - Distinguish initialized static analysis memory (`read_bytes`) from raw file bytes and runtime memory.
3. **Read-Only Provider Discipline**:
   - Ghidra uses ephemeral/owned databases without modifying target executable bytes; Windows Ghidra P0 is strictly read-only (`annotate_native_function`, `set_address_name`, signature/struct edits are unavailable on Windows P0).
   - IDA attached GUI (`"protocol": "native"`) never saves or closes the GUI database; Hex-Rays headless (`"protocol": "hexrays"`) is the only IDA profile accepting `.idb`/`.i64` and always analyzes a private read-only copy.
