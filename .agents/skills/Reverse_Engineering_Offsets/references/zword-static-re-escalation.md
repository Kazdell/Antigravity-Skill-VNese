# Zword Static RE & 4-Tier Offset Escalation Playbook

> Nạp tệp này từ [`Reverse_Engineering_Offsets`](../SKILL.md), [`/mod-dump`](../../mod-dump/SKILL.md) hoặc [`/mod-debug`](../../mod-debug/SKILL.md) khi dumper thông thường thất bại (metadata mã hóa, stripped binary, obfuscated symbols, hoặc offset bị gãy sau bản cập nhật lớn).

---

## 1. Thang Leo Thang 4 Nấc Khi Kẹt Tìm Offset (Escalation Ladder)

Luôn đi từ rẻ/tĩnh đến sâu/động — dừng ngay tại nấc đầu tiên tìm ra bằng chứng **`Observed`**:

| Nấc | Công cụ & Kỹ thuật | Khi nào dùng | Đầu ra cần thu |
| --- | --- | --- | --- |
| **Nấc 1 — SDK / Metadata Dumper** | `Il2CppDumper` / `Cpp2IL`, `dnSpy` / `de4dot`, `Dumper-7` / `UE4SS`, `GDRE Tools`, `jadx` | Mặc định bước đầu với Unity, UE, Godot, Java. | `dump.cs`, `SDK.hpp`, `script.json`, `.gd` source. |
| **Nấc 2 — Zword MCP / CLI (Agent Static RE Primary)** | `zword-mcp` (`--tools compact`) hoặc `zword.exe` (`D:\Modding\Tool\StaticAnalysis\zword\`) | Dumper fail, binary Native C++ bị strip, tìm xref chuỗi/hằng số/RTTI/vtable, đọc pseudocode kèm byte gốc, hoặc khôi phục AOB sau patch lớn trong vài giây. | `Module + RVA`, byte-backed pseudocode (`compact_evidence: true`), instruction bytes / AOB signature, struct field offset. |
| **Nấc 3 — Live Memory & HWBP** | `src\Probe\phase0_probe.cpp`, `x64dbg` (*Find out what accesses/writes*), `ReClass.NET` | Đã có giá trị hiển thị trên HUD (HP, Gold, tọa độ) hoặc cần xác minh struct padding/header (`+0x10`, `+0x20`) trực tiếp trên RAM thật. | Lệnh ghi trực tiếp (`mov [rcx+0x48], eax`), 64–128B hex dump xác nhận `Observed`. |
| **Nấc 4 — Dynamic Runtime Tracing** | `Frida` (`Interceptor.attach`, `Stalker`), `GDB/LLDB`, memory dump sau giải mã (Scylla) | Giá trị/metadata bị giải mã lúc runtime, logic nằm trong packer/VM, hoặc pointer sinh động phức tạp. | Dump bộ nhớ đã giải mã + log tham số/giá trị trả về thực tế. |

---

## 2. Playbook Zword MCP & CLI (Agent Primary)

### 2.1 Cấu Hình Store & Import Roots
- **Binary**: `D:\Modding\Tool\StaticAnalysis\zword\zword-mcp.exe` (MCP) & `zword.exe` (CLI, đã có trong User `PATH`).
- **Store dùng chung**: `C:\Users\ACER\AppData\Local\zword\store` (NTFS ACL private; kết quả import/decompile lưu bền vững qua nhiều phiên).
- **Import Roots cho MCP**: `C:\Users\ACER\zword\samples` và `D:\Modding`. Nếu binary game nằm ở ổ khác (VD: `D:\SteamLibrary\...`), sao chép binary mục tiêu sang `C:\Users\ACER\zword\samples\<game>\` hoặc gọi trực tiếp `zword.exe --store "$env:LOCALAPPDATA\zword\store" ...`.
- **Tái sử dụng `binary_id`**: Mọi tool phân tích đều trả về `resolved_input.binary_id`. Với file lớn (như `GameAssembly.dll`), truyền **`binary_id`** thay cho `path` ở các lần gọi đọc tiếp theo (`read_decompilation`, `instructions_at`, `read_artifact_bytes`) để không hash lại toàn file.

### 2.2 Bản Đồ Lệnh 1-Call (`--tools compact`)
| Nhu cầu RE Offset | Tool MCP gọi trực tiếp | Ví dụ tham số |
| :--- | :--- | :--- |
| Tìm hàm dùng chuỗi anchor (`"GWorld"`, `"None"`, `"Health"`) | `find_string` | `{"path":"D:\\Modding\\...\\Game.exe","text":"PlayerHealth","decompile_rows":2}` |
| Tìm hàm/import/export theo tên | `find_function` | `{"path":"Game.exe","name":"LoadMetadataFile"}` |
| Tìm hàm chứa một địa chỉ VA/RVA | `function_at` | `{"path":"Game.exe","address":"0x1402A3B10"}` |
| Đọc giả mã C kèm chứng cứ byte gốc | `decompile` | `{"path":"Game.exe","address":"0x1402A3B10","compact_evidence":true,"instruction_limit":32}` |
| Đọc byte lệnh gốc để tạo AOB Signature | `instructions_at` | `{"binary_id":"<id>","address":"0x1402A3B10","count":16}` |
| Tìm mẫu lệnh (`call ->...`, `mov ...`) hoặc hằng số | `search_instructions` / `search_constants` | `{"path":"Game.exe","pattern":"call ->CreateFileW"}` |
| Lần ngược caller / callee / tham số truyền vào | `xrefs`, `callers`, `callees`, `caller_args` | `{"path":"Game.exe","address":"0x1402A3B10"}` |
| Đọc vtable / C++ class layout / RTTI | `read_class`, `metadata` | `{"path":"Game.exe","name":"Player"}` |
| Giả lập nhanh hàm thuần (hash/decrypt/checksum) | `emulate_function` | `{"path":"Game.exe","name":"decrypt_key","args":["str:test"]}` |
| Công cụ chuyên sâu (AOB byte `search_bytes`, `read_pe_resources`, `start_sweep`, CIL/DEX/JVM) | `discover_tools` -> `invoke_tool` / `invoke_read_tool` | `discover_tools {"query":"search_bytes"}` -> `invoke_tool {"name":"search_bytes","arguments":{...}}` |

### 2.3 Chiến Lược Khôi Phục RTTI / Vtable & AOB (Native C++ Stripped Binary)
1. Dùng `find_string` tìm tên class MSVC RTTI (`.?AVPlayer@@`, `.?AVEntityManager@@`) hoặc gọi `read_class` / `metadata` để lấy trực tiếp cây class & vtable đã demangle.
2. Dùng `xrefs` lần ngược từ TypeDescriptor / vtable sang **Constructor** (`lea rax, [vtable]; mov [rcx], rax`) → gọi `decompile` (`compact_evidence: true`) đọc kích thước object (`operator new(size)`) và toàn bộ field offset được khởi tạo.
3. Gọi `instructions_at` tại entry/callsite (12–16 lệnh) → wildcard các byte displacement/call 4-byte (`?? ?? ?? ??`) để chốt **AOB Signature** lưu vào `OFFSETS_DICTIONARY.md`.
4. Nếu cần kiểm tra nhanh AOB vừa tạo trên binary mới: `discover_tools {"name":"search_bytes"}` → `invoke_read_tool` xác nhận chỉ khớp **duy nhất 1 vị trí** (`unique match`).

### 2.4 Zword CLI Nhanh (Khi File Nằm Ngoài `--import-root`)
```powershell
$store = "$env:LOCALAPPDATA\zword\store"
zword --store $store inspect "D:\SteamLibrary\...\Game.exe"
# Xem danh sách đầy đủ subcommand CLI:
zword --help
```

---

## 3. Escalation Thủ Công (Ghidra GUI — User-Driven Fallback)

Chỉ chuyển sang **Ghidra GUI** (`D:\Modding\Tool\StaticAnalysis\Ghidra`) khi **User chủ động mở trực tiếp** cho các tình huống Zword không tối ưu bằng tương tác người-máy:
- Binary bị obfuscate/pack/virtualize nặng cần đặt lại tên struct, chỉnh type thủ công và nhìn CFG graph kéo-thả nhiều giờ.
- Kiến trúc embedded/retro lạ không nằm trong nhóm ISA chính của Zword (`x86-64`, `i386`, `AArch64`, `ARM`, `RISC-V`, `PowerPC`, `MIPS`).
- Nạp script cộng đồng đặc thù như `ghidra_with_struct.py` của `Il2CppDumper` để User duyệt trực quan trong Ghidra UI.
