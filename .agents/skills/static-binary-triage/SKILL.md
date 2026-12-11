---
name: static-binary-triage
description: "Dịch ngược tĩnh không chạy file (PE/ELF/Mach-O/APK/asar/UnityFS/IL2CPP/Go/Rust/WASM/Firmware/YARA/SQLite)."
---

# /static-binary-triage — Execution-Free Static Binary & Package Triage (REA v7.0.0)

Quy trình khảo sát tĩnh an toàn, không thực thi tập tin mục tiêu, tuân thủ nguyên tắc **Summary-First (auto-summary 32 KiB)** và **Evidence Provenance (`Observed` vs `Inferred` vs `Unknown`, Evidence Format 2)**.

> **Instruction truy cập tài liệu chuyên sâu**:
> Toàn bộ **154 cẩm nang kỹ thuật** (`guides/*.md` + `README_vi.md`), **8 cẩm nang điều phối** (`references/*.md`) và bộ bridge scripts (`resources/bridge/`) nằm trong thư mục của skill `reverse-engineer-anything`. Dùng `read_file` mở trực tiếp file tương ứng khi cần tra cứu chi tiết.

## 0. Tầng 0 — `leanrea` CLI & Zword Fast-Path (Agent Primary Static RE)

> **Nguyên tắc *"Turns cost more than bytes"*:** Dùng CLI local (`< 5s`) hoặc **Zword MCP 1-call** (`inspect_artifact`, `find_string`, `find_function`, `decompile` + `compact_evidence: true`, `xrefs`, `read_class`). Chỉ leo thang sang REA specialized inspectors hoặc **Ghidra GUI** (User tự mở) cho định dạng ngoài phạm vi Zword (UnityFS/UEFI/8051/m68k/obfuscation nặng).

- **Kỷ luật thực thi nhanh**:
  1. **Work on a copy**: Giải nén/sao chép mục tiêu vào `$env:TEMP\re\<name>` (hoặc `scratch/re/<name>`), tái sử dụng bản đã giải nén.
  2. **Cheapest inventory first**: Nhận diện magic bytes/loại tệp $\rightarrow$ `strings`, imports/exports, hoặc unpacker trước; **chỉ decompile khi thực sự cần**.
  3. **Tìm bằng `rg -uu` & cắt lát file lớn**: Bundler hay giấu code trong `.webpack/`, `.vite/` nên luôn dùng `rg -uu`. Tuyệt đối không đọc cả file minified/disassembly — cắt lát (`rg -uu -o ".{0,200}NEEDLE.{0,200}" F | Select-Object -First 20`) hoặc dump disassembly 1 lần ra file rồi grep.
  4. **Gom probe 1 lượt (`<= 8.8 KB`)**: Ghép các lệnh dò độc lập vào 1 lần gọi `pwsh` với marker `--- NAME`; nhắm 2–4 tool calls là đủ trả lời, mọi phát hiện ghi rõ `Observed` (`file:line`/RVA) / `Inferred` / `Unknown`.

| Mục tiêu / Magic | CLI Fast-Path (Tầng 0 — Chạy Ngay) | Khi nào leo thang Zword MCP / REA |
| :--- | :--- | :--- |
| **Windows PE (`.exe`/`.dll`/`.node`)** | `diec T`; `dumpbin /exports /imports T` hoặc `rabin2 -I/-E/-i T`; `llvm-objdump -d -M intel -C T > "$D\dis.txt"` | Cần giả mã C++ phức tạp / struct / xrefs / AOB $\rightarrow$ **Zword MCP** (`decompile` + `compact_evidence: true`, `read_class`, `xrefs`) |
| **Unity Mono / `.NET`** | `ilspycmd -p -o "$D\src" T.dll` rồi `rg -uu` (`DllImport` cho native call) | Bundle single-file/NativeAOT/CIL strip $\rightarrow$ **Zword MCP** (`discover_tools {"query":"cil"}` / `decompile`) hoặc REA `inspect_managed_artifact` |
| **Electron (`app.asar`)** | `npx -y @electron/asar extract app.asar "$env:TEMP\re\asar"` $\rightarrow$ `rg -uu -o --glob "!node_modules/**" ".{0,120}(ipcMain\|ipcRenderer\|contextBridge\|preload:).{0,140}"`; `npx -y @electron/fuses read` | Cần đồ thị IPC quy mô lớn / semantic taint $\rightarrow$ REA `analyze_javascript_application` |
| **Web / Minified JS & Hermes** | Tìm `sourceMappingURL`; hoặc `npx -y prettier --parser babel F > F.pretty.js` rồi cắt lát. Hermes (`c6 1f bc 03`): `hermes-dec` / `hbc-decompiler` | Cần khôi phục toàn bộ bundle hoặc hook runtime |
| **Android APK / Flutter** | `jadx -d "$D\src" --show-bad-code app.apk` + `rg -uu`; res: `apktool d --no-src`. `libflutter.so` $\rightarrow$ `blutter` (snapshot hash tại `libapp.so` magic `f5 f5 dc dc` +20 = 32 hex) | R8 obfuscation sâu hoặc native JNI `.so` cần trace |
| **iOS `.ipa` / Mach-O / `.dylib`** | Unpack `.ipa` (`.zip`) vào `$env:TEMP\re\<name>`; kiểm kê `Info.plist`, `Payload/*.app/Frameworks/*.dylib`, `LC_LOAD_DYLIB`; **FairPlay `cryptid` gate** (`llvm-objdump --macho --private-headers` hoặc Zword `metadata`: nếu `cryptid == 1` $\rightarrow$ dừng, báo `Encrypted FairPlay`) | Phân tích Mach-O/`.dylib` không mã hóa $\rightarrow$ **Zword MCP** (`find_string` $\rightarrow$ `xrefs` $\rightarrow$ `decompile` + `compact_evidence: true`) |
| **Go / Rust / WASM / SQLite** | Go: `go version -m T`, `go tool nm T`. Rust: `cargo audit bin T`, `/rustc/[0-9a-f]{40}`. WASM: `wasm-objdump -x`, `wasm-decompile`. SQLite: copy DB + `-wal`, `sqlite3 "file:C?mode=ro" ".schema"` | Cần audit binary hardening/YARA/cấu trúc đặc thù |

## 1. Bảng Điều Hướng Công Cụ Theo Định Dạng Mục Tiêu (REA v7.0.0 Escalation)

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
3. **Bước 3 — Dịch ngược Hàm / Luồng dữ liệu (Zword MCP Primary)**:
   - Với native/bytecode binary (PE, ELF, Mach-O, CIL, DEX, JVM, WASM, dyldcache/kernelcache): gọi trực tiếp **Zword MCP** (`find_string` / `find_function` / `list_functions` $\rightarrow$ `decompile` với `compact_evidence: true` & `instruction_limit` $\rightarrow$ `xrefs` / `callers` / `callees` / `caller_args` / `read_class` / `emulate_function`). Dùng `discover_tools` + `invoke_tool` cho chuyên mục mở rộng (`search_bytes`, `start_sweep`, `read_pe_resources`, `android_resources`).
   - Truyền `binary_id` (từ `resolved_input`) ở các lần gọi đọc tiếp theo để tránh re-hash. Chỉ bàn giao cho User mở **Ghidra GUI** khi gặp kiến trúc lạ (raw 8051/m68k) hoặc cần chỉnh sửa graph/struct thủ công dài hạn.
4. **Bước 4 — Lập Báo cáo Bằng chứng (Evidence Ledger)**:
   - Ghi báo cáo kèm SHA-256/`binary_id`, địa chỉ VA/RVA/file offset, raw instruction bytes (từ `compact_evidence: true`) và phân loại rõ `Observed` / `Inferred` / `Unresolved (FILL)`.
   - **Quy tắc `Unresolved (FILL)`**: Mọi offset, signature hoặc key chưa đo trực tiếp trong phiên **CẤM đoán mò** — xuất placeholder `FILL` kèm đúng 1 lệnh CLI hoặc lời gọi Zword MCP dùng để đo ra giá trị thật.

## 3. Patch Verification Ledger & Kỷ Luật Systems/RE (Trong Phạm Vi `.agents/state/RoE.md`)

Áp dụng khi thực hiện kiểm chứng sửa đổi binary/container hợp lệ (`Own Build / Local Lab / CTF / Offline Mod`) hoặc audit chống chỉnh sửa:

- **Patch Verification Ledger (Trước $\rightarrow$ Sau)**:
  1. **Work-on-copy**: Tuyệt đối giữ nguyên bản gốc; chỉ thao tác trên bản sao trong `$env:TEMP\re\<name>` hoặc `scratch/re/<name>`.
  2. **Bảng đối chiếu bắt buộc**: Ghi đủ `SHA-256` trước & sau, `binary_id`, địa chỉ `VA / RVA / file offset`, `raw bytes / instruction` trước & sau.
  3. **Post-Patch Verify**: Kiểm chứng lại bản đã sửa qua **Zword MCP** (`instructions_at` / `decompile`) trước khi đóng gói/test local (Android: `apktool b` $\rightarrow$ `zipalign` $\rightarrow$ `apksigner verify`; iOS local test: đối chiếu `Info.plist` + `LC_LOAD_DYLIB` + `zsign` trên môi trường lab).
- **4 Kỷ Luật Systems/RE Bắt Buộc**:
  1. **Reverse-Path (LIFO) & Partial-Failure Safe**: Mọi `acquire` (`handle`, `VirtualProtect`, `mmap`, `callback`) phải có cặp `release` ngược thứ tự và an toàn khi thất bại nửa chừng.
  2. **Fallback Ladder (`Derivation > Version-Pin`)**: `Debug Symbols` $\rightarrow$ `Unique Pattern (tight anchor bytes)` $\rightarrow$ `Version-Pinned Offset (ghi rõ build)` $\rightarrow$ `Loud Fail`; cấm trộn pin và derivation gây lệch ngầm.
  3. **Minimum-Access Handle**: Phase-0 Read-Only Probe chỉ mở quyền đọc tối thiểu (`PROCESS_VM_READ`), đóng handle trên mọi nhánh thoát.
  4. **Alignment & Checksum Ripple**: Bảo toàn section/page alignment, cập nhật mọi offset downstream và tính lại checksum container sau khi chỉnh sửa.
- **Defensive Anti-Tamper Quick-Check (cho Own Build / Audit)**: Xác định logic gate/license có nằm thuần client-side không, gói có kiểm tra chữ ký toàn vẹn (`codesign`/APK v2–v3/checksum) không, và trạng thái trọng yếu có được xác thực phía server không.
