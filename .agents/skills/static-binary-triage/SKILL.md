---
name: static-binary-triage
description: >-
  Khảo sát nhanh và dịch ngược tĩnh (Execution-Free Static Triage) cho các tập tin
  PE (.exe/.dll/.sys), ELF (.so/.ko/core), Mach-O, Android APK (.apk/.aab),
  Electron/JS (.asar), UnityFS AssetBundle, .NET/IL2CPP, Bun/Deno, Go/Rust/Python/Erlang/WASM/EVM,
  UEFI/Firmware, YARA, Binary Hardening và SQLite mà không cần chạy chương trình mục tiêu.
---

# /static-binary-triage — Execution-Free Static Binary & Package Triage (REA v7.0.0)

Quy trình khảo sát tĩnh an toàn, không thực thi tập tin mục tiêu, tuân thủ nguyên tắc **Summary-First (auto-summary 32 KiB)** và **Evidence Provenance (`Observed` vs `Inferred` vs `Unknown`, Evidence Format 2)**.

> **Instruction truy cập tài liệu chuyên sâu**:
> Toàn bộ **154 cẩm nang kỹ thuật** (`guides/*.md` + `README_vi.md`), **8 cẩm nang điều phối** (`references/*.md`) và bộ bridge scripts (`resources/bridge/`) nằm trong thư mục của skill `reverse-engineer-anything`. Dùng `read_file` mở trực tiếp file tương ứng khi cần tra cứu chi tiết.

## 1. Bảng Điều Hướng Công Cụ Theo Định Dạng Mục Tiêu

| Loại Tập Tin / Gói | Công cụ MCP / CLI đầu tiên (Target-Free / Session) | Tài liệu trong `reverse-engineer-anything/guides/` |
| :--- | :--- | :--- |
| **Windows PE (`.exe`, `.dll`, `.sys`, `.lnk`)** | `inspect_binary_hardening`, `inspect_pe_imports`, `inspect_pe_certificates`, `inspect_pe_load_config`, `inspect_pe_resources`, `inspect_native_exports`, `inspect_windows_shortcut` | `binary-hardening.md`, `pe-imports.md`, `pe-certificates.md`, `pe-load-config.md`, `pe-overlay.md`, `pe-unwind-ranges.md`, `windows-shortcut.md` |
| **Linux ELF / DWARF / Kernel / Core** | `inspect_binary_hardening`, `inspect_binary_layout`, `inspect_elf_notes`, `inspect_elf_dependencies`, `inspect_elf_debug_link`, `inspect_elf_unwind_ranges`, `inspect_dwarf_units`, `inspect_native_initializers`, `inspect_kernel_module`, `inspect_kernel_build_config`, `inspect_recorded_crash` | `binary-diagnostics.md`, `elf-notes.md`, `elf-dependencies.md`, `elf-debug-link.md`, `elf-unwind-ranges.md`, `dwarf-units.md`, `native-initializers.md`, `kernel-modules.md`, `kernel-build-config.md`, `recorded-crashes.md` |
| **macOS / iOS (`.app`, `.ipa`, `.pkg`, Mach-O)** | `open_bundle_resources`, `inspect_macho`, `inspect_binary_hardening`, `inspect_apple_ips` | `apple-application-analysis.md`, `apple-ips.md`, `macho-function-starts.md`, `macos-pkg.md` |
| **Android (`.apk`, `.aab`, boot/sparse/vbmeta/DTBO)** | `inspect_apk_signature`, `inspect_android_package` -> `search_android_classes` -> `inspect_android_method`, `inspect_artifact` (boot/sparse/DTBO/OTA) | `android-analysis.md`, `apk-signature.md`, `apktool-resource-analysis.md`, `android-boot-image.md`, `android-sparse-image.md`, `android-vbmeta.md`, `android-dtbo.md` |
| **Electron / JS / Bun / Deno** | `analyze_javascript_application` (`detail: "summary"`), `inspect_electron_fuses`, `audit_release_exposure`, `open_binary` + `inspect_artifact` (Bun/Deno standalone) | `javascript-artifact-reconstruction.md`, `electron-fuses.md`, `release-exposure.md`, `bun-standalone.md`, `deno-standalone.md`, `v8-code-cache.md` |
| **UnityFS / IL2CPP / .NET / Game Assets** | `open_binary` + `inspect_artifact` (**UnityFS v6–8** `.bundle`/`.ab`, Godot `.pck`), `inspect_il2cpp_metadata`, `inspect_managed_artifact`, Switch NSO/NRO & ROMs | `unityfs.md`, `il2cpp-metadata.md`, `managed-code-analysis.md`, `dotnet-bundles.md`, `ghidra-nativeaot.md`, `godot-pck.md`, `switch-executables.md`, `gpu-asset-headers.md` |
| **UEFI & Embedded Firmware (Offline)** | `inspect_uefi_firmware`, `inspect_uefi_nvram` (AMI/EDK2), `inspect_firmware_vector_table`, `inspect_artifact` (FIT/uImage/ESP/Image4/MBN/UBI/UF2/HEX), `inspect_firmware_regions` (Linux) | `firmware-analysis.md`, `firmware-vector-tables.md`, `fit-images.md`, `uimage.md`, `esp-image.md`, `esp-nvs.md`, `image4-containers.md`, `qualcomm-mbn-images.md`, `ubi-images.md` |
| **Go / Rust / Python `.pyc` / Erlang / WASM / EVM** | `inspect_go_binary`, `inspect_rust_binary`, `inspect_python_pyc` (3.7–3.15), `inspect_erlang_beam`, `inspect_wasm_artifact`, `inspect_evm_interface`, `inspect_model_artifact` | `go-binaries.md`, `rust-binaries.md`, `python-pyc.md`, `python-packaged-applications.md`, `erlang-beam.md`, `wasm-artifacts.md`, `evm-bytecode.md`, `model-artifacts.md` |
| **Packages / Containers / YARA / SQLite / Logs** | `inspect_yara_matches`, `inspect_deb_package`, `inspect_vsix_package`, `inspect_nuget_nupkg`, `inspect_maven_gradle_metadata`, `inspect_oci_image_layout`, `inspect_sqlite_database`, `compare_artifacts` | `yara-matches.md`, `deb-package.md`, `vsix-package.md`, `nuget-nupkg.md`, `maven-gradle-metadata.md`, `oci-image-layout.md`, `sqlite-databases.md`, `kubernetes-audit-logs.md` |

## 2. Quy Trình 4 Bước Phân Tích Tĩnh Sâu (Deep Static Analysis)

1. **Bước 1 — Định danh & Kiểm tra Bề mặt (Surface Triage)**:
   - Chạy các công cụ target-free ở bảng trên với `detail: "summary"` để thu thập SHA-256 (`subject.identity`), trạng thái hardening, bảng import/export, chuỗi ký tự, chữ ký số và cấu trúc gói.
2. **Bước 2 — Phân trang có chọn lọc (`inspect_analysis_view`)**:
   - Dùng `normalized_result.parent_evidence_id` thu được để truy vấn đúng trang/module/collection/symbol cần tìm thay vì kéo toàn bộ dữ liệu lớn vào ngữ cảnh.
3. **Bước 3 — Dịch ngược Hàm / Luồng dữ liệu (Decompilation & Cross-References)**:
   - Với native binary cần đọc giả mã C/Assembly: gọi `open_binary` (chọn `ghidra` >= 12.2, `ida` profile `hexrays`/headless/`native`, `hopper`, hoặc `kuna` trên Linux/macOS), dùng `search_strings` / `list_procedures` định vị hàm, sau đó gọi `analyze_function` và phân trang các facet `pseudocode`, `assembly`, `callers`, `callees`, `value_flow_operations`.
4. **Bước 4 — Đóng phiên & Lập Báo cáo Bằng chứng (Evidence Ledger)**:
   - Luôn gọi `close_binary` khi kết thúc phiên native (dùng `reset_investigation(save_path)` nếu cần checkpoint toàn bộ phiên).
   - Ghi báo cáo kèm `evidence_id`, địa chỉ VA/RVA/file offset và phân loại rõ `Observed` / `Inferred` / `Unknown`.
