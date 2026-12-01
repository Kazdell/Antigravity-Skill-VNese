# Ghidra Headless & 4-Tier Offset Escalation Playbook

> Nạp tệp này từ [`Reverse_Engineering_Offsets`](../SKILL.md), [`/mod-dump`](../../mod-dump/SKILL.md) hoặc [`/mod-debug`](../../mod-debug/SKILL.md) khi dumper thông thường thất bại (metadata mã hóa, stripped binary, obfuscated symbols, hoặc offset bị gãy sau bản cập nhật lớn).

---

## 1. Thang Leo Thang 4 Nấc Khi Kẹt Tìm Offset (Escalation Ladder)

Luôn đi từ rẻ/tĩnh đến sâu/động — dừng ngay tại nấc đầu tiên tìm ra bằng chứng **`Observed`**:

| Nấc | Công cụ & Kỹ thuật | Khi nào dùng | Đầu ra cần thu |
| --- | --- | --- | --- |
| **Nấc 1 — SDK / Metadata Dumper** | `Il2CppDumper` / `Cpp2IL`, `dnSpy` / `de4dot`, `Dumper-7` / `UE4SS`, `GDRE Tools`, `jadx` | Mặc định bước đầu với Unity, UE, Godot, Java. | `dump.cs`, `SDK.hpp`, `script.json`, `.gd` source. |
| **Nấc 2 — Ghidra Headless (Tự Động Không GUI)** | `analyzeHeadless` / PyGhidra + post-script (string/xref/RTTI/vtable/AOB) hoặc nạp `ghidra_with_struct.py` | Dumper fail, binary Native C++ bị strip, cần batch scan hàng loạt hàm/xref hoặc khôi phục AOB sau patch lớn mà không tốn RAM mở GUI. | `Module + RVA`, disassembly/decompiled pseudocode, AOB signature, struct field offset. |
| **Nấc 3 — Live Memory & HWBP** | `ghidra` debugger MCP (`debugger_read_memory`, `debugger_set_breakpoint`), `x64dbg` (*Find out what accesses/writes*), `ReClass.NET`, Phase-0 Read-Only CLI Probe | Đã có giá trị hiển thị trên HUD (HP, Gold, tọa độ) hoặc cần xác minh struct padding/header (`+0x10`, `+0x20`) trực tiếp trên RAM thật. | Lệnh ghi trực tiếp (`mov [rcx+0x48], eax`), 64–128B hex dump xác nhận `Observed`. |
| **Nấc 4 — Dynamic Runtime Tracing** | `Frida` (`Interceptor.attach`, `Stalker`), `GDB/LLDB`, memory dump sau giải mã (Scylla) | Giá trị/metadata bị giải mã lúc runtime, logic nằm trong packer/VM, hoặc pointer sinh động phức tạp. | Dump bộ nhớ đã giải mã + log tham số/giá trị trả về thực tế. |

---

## 2. Playbook Ghidra Headless (`analyzeHeadless`)

### 2.1 Định Vị `analyzeHeadless` (Không Hardcode Ổ Đĩa)
Kiểm tra theo thứ tự:
1. Biến môi trường `$env:GHIDRA_INSTALL_DIR` → `$env:GHIDRA_INSTALL_DIR\support\analyzeHeadless.bat` (Windows) hoặc `support/analyzeHeadless` (Linux/macOS).
2. `Get-Command analyzeHeadless` / `which analyzeHeadless` trên `PATH`.
3. Thư mục công cụ cấu hình cục bộ (`$env:MODDING_TOOLS\StaticAnalysis\Ghidra\support\analyzeHeadless.bat`).

### 2.2 Quy Tắc Chống OOM & Tái Sử Dụng Project
- Luôn chỉ định `-analysisTimeoutPerFile 300` (hoặc nhỏ hơn cho DLL lớn như `GameAssembly.dll` > 50 MB) và đặt `MAXMEM=6G` (hoặc tối đa 50% RAM máy) trước khi chạy.
- **Lần đầu**: import & phân tích một lần vào thư mục project tạm (`./ghidra_proj`), **không** xóa project giữa chừng.
- **Các lần truy vấn tiếp theo**: dùng `-process <binary_name> -noanalysis -postScript <script.py>` để chạy script tức thì trong vài giây (0 phút phân tích lại!).
- Với `GameAssembly.dll` khổng lồ: tắt các analyzer không cần thiết trong pre-script hoặc dùng `-noanalysis` sau khi đã nạp `script.json` của `Il2CppDumper`.

### 2.3 Các Lệnh Mẫu Chuẩn Thực Chiến

**A. Lần đầu import binary + tìm chuỗi/xref & xuất báo cáo JSON/TXT:**
```powershell
$env:MAXMEM = "6G"
& "$GHIDRA_HOME\support\analyzeHeadless.bat" ".\ghidra_proj" "TargetGame" `
  -import "path\to\Game.exe" `
  -analysisTimeoutPerFile 300 `
  -scriptPath ".\scripts\ghidra" `
  -postScript FindStringXrefs.py "PlayerHealth" ".\scratch\xrefs_health.txt"
```

**B. Tái chạy script truy vấn tức thì trên project đã phân tích (`-noanalysis`):**
```powershell
& "$GHIDRA_HOME\support\analyzeHeadless.bat" ".\ghidra_proj" "TargetGame" `
  -process "Game.exe" -noanalysis `
  -scriptPath ".\scripts\ghidra" `
  -postScript ExtractAobAndRva.py "0x1402A3B10" ".\scratch\aob_out.txt"
```

**C. Nạp tự động `script.json` (Il2CppDumper) vào Ghidra Headless:**
```powershell
& "$GHIDRA_HOME\support\analyzeHeadless.bat" ".\ghidra_proj" "UnityGame" `
  -import "path\to\GameAssembly.dll" -noanalysis `
  -scriptPath "path\to\Il2CppDumper" `
  -postScript ghidra_with_struct.py
```

### 2.4 Mẫu Ghidra Headless Script Nhẹ (Tìm String Xref → Hàm Gọi → RVA + AOB)
Lưu vào `scripts/ghidra/FindStringXrefs.py` (tương thích Jython trong Ghidra Headless):
```python
#@category Modding.Headless
from ghidra.program.model.symbol import RefType

args = getScriptArgs()
needle = args[0] if len(args) > 0 else "Health"
out_path = args[1] if len(args) > 1 else "xrefs_out.txt"

base = currentProgram.getImageBase()
listing = currentProgram.getListing()
ref_mgr = currentProgram.getReferenceManager()
fm = currentProgram.getFunctionManager()

lines = []
for data in listing.getDefinedData(True):
    val = data.getDefaultValueRepresentation()
    if val and needle.lower() in val.lower():
        addr = data.getAddress()
        for ref in ref_mgr.getReferencesTo(addr):
            from_addr = ref.getFromAddress()
            fn = fm.getFunctionContaining(from_addr)
            fn_name = fn.getName() if fn else "<no_func>"
            rva = from_addr.subtract(base)
            fn_rva = fn.getEntryPoint().subtract(base) if fn else -1
            lines.append("STR=%s | CALLSITE_RVA=0x%x | FUNC=%s | FUNC_RVA=0x%x" % (val, rva, fn_name, fn_rva))

with open(out_path, "w") as f:
    f.write("\n".join(lines[:200]))
print("[Headless] Wrote %d matches to %s" % (len(lines[:200]), out_path))
```

### 2.5 Chiến Lược Khôi Phục RTTI / Vtable (Native C++ Stripped Binary)
1. Tìm chuỗi tên class MSVC RTTI (`.?AVPlayer@@`, `.?AVEntityManager@@`).
2. Lần ngược Xref từ TypeDescriptor → `RTTICompleteObjectLocator` → mảng **vtable** (slot `vtable - 0x08` trên x64 chứa con trỏ tới COL).
3. Kiểm tra Xref tới địa chỉ đầu vtable để tìm ngay **Constructor** (`lea rax, [vtable]; mov [rcx], rax`) — từ Constructor đọc thẳng toàn bộ kích thước object (`operator new(size)`) và khởi tạo từng field offset!
4. Xuất AOB signature (wildcard các byte displacement/call 4-byte `?? ?? ?? ??`) cho hàm mục tiêu để chống lệch ở bản patch sau.

---

## 3. Kết Hợp Ghidra MCP (Khi Đã Có Phiên Ghidra Live)

Nếu workspace có Ghidra MCP server đang bật:
1. Gọi `list_instances` → `connect_instance` trước; ưu tiên đọc tĩnh read-only (không sửa DB Ghidra nếu không cần).
2. Khi cần xác minh live offset (Nấc 3): `debugger_attach` → `debugger_modules` (lấy `ModuleBase`) → `debugger_read_memory` (đọc 64–128 bytes hex dump quanh struct đích) → đối chiếu với HUD game → `debugger_detach` sạch khi xong.
