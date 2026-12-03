---
name: mod-dump
description: >-
  Thực thi trích xuất SDK / mã nguồn game (Dumper-7 cho UE, Il2CppDumper/Cpp2IL
  cho Unity IL2CPP, dnSpy/de4dot cho Mono, GDRE cho Godot, jadx cho Java), xác
  minh offset thực tế và lưu vào OFFSETS_DICTIONARY.md.
---

# /mod-dump — SDK Extraction & 3-Layer Zero-Drift Offset Lock

> **Skill Navigation**: [`/mod-master`](../mod-master/SKILL.md) | [`/mod-plan`](../mod-plan/SKILL.md) ➔ `/mod-dump` ➔ [`/mod-create`](../mod-create/SKILL.md) ➔ [`/mod-test`](../mod-test/SKILL.md) ➔ [`/mod-debug`](../mod-debug/SKILL.md) ➔ [`/handover`](../handover/SKILL.md)

## CRITICAL RULES (ZERO-DRIFT OFFSET POLICY)
1. **Engine First & Reuse Valid Dump**: Xác nhận đúng Engine trước khi chọn dumper; nếu đã có `dump.cs` / `SDK.hpp` khớp phiên bản game hiện tại, dùng lại ngay không dump thừa.
2. **Passive Read Only**: Không ghi đè hay vá bộ nhớ game trong bước dump và thăm dò.
3. **Zero Guessing**: Cấm tính nhẩm padding struct bằng mắt hoặc tin mù offset trên web/forum (mọi nguồn cộng đồng mặc định là `Inferred`). Đọc **Engine ABI Cheat Sheet** trong [`Reverse_Engineering_Offsets/SKILL.md`](../Reverse_Engineering_Offsets/SKILL.md).
4. **CLI Fast-Path, `rg -uu` & Inventory Diffing (`leanrea`)**: Luôn thao tác trên bản copy (`$env:TEMP\re\...` hoặc `dump\v{version}\`); quét thư mục đã giải nén bằng `rg -uu` và cắt lát quanh từ khóa (`rg -o ".{0,200}NEEDLE.{0,200}"`) thay vì đọc nguyên file `dump.cs`/`SDK.hpp` khổng lồ. Khi game ra bản mới, diff inventory (`dump.cs` signatures, `dumpbin /exports`, `ilspycmd` types) trước khi mở Ghidra dịch ngược lại.
5. **3-Layer Hard Gate (Bắt buộc trước `/mod-create` cho Track A/B/D)**: Mọi offset phải đi qua đủ 3 lớp: **Evidence/Resolve-Once** → **`static_assert(offsetof)`** → **Phase-0 Live Memory Probe (Gate B)**.

---

## 1. Quy Trình Dump Theo Từng Engine (`$env:MODDING_TOOLS` / `PATH` Auto-Detect)

- **Unreal Engine 4/5 (`Dumper-7`)**:
  - Công cụ: `Tool\UnrealEngine\Dumper-7\Dumper-7.dll` + Injector `Tool\Memory_Analysis\SystemInformer\SystemInformer.exe`.
  - Đợi game vào hẳn sảnh chính -> Inject `Dumper-7.dll` -> Thu `SDK.hpp`, `NameArray.hpp` tại thư mục game hoặc `Documents\Dumper-7\{GameName}\`. (Nếu bị mã hóa GNames, đọc [`Reverse_Engineering_Offsets/SKILL.md`](../Reverse_Engineering_Offsets/SKILL.md)).
- **Unity IL2CPP (`Il2CppDumper` / `Cpp2IL`)**:
  - Chạy `Tool\Unity\IL2CPP\Il2CppDumper\Il2CppDumper.exe` với `GameAssembly.dll` + `global-metadata.dat` -> sinh `dump.cs`, `script.json`, `il2cpp.h`.
  - Nếu tên hàm bị làm rối/trống -> chuyển sang `Tool\Unity\IL2CPP\Cpp2IL\Cpp2IL.exe --game-path "<dir>" --exe-name "<exe>"`.
- **Unity Mono (`dnSpy` / `de4dot`)**:
  - Mở `<game>_Data\Managed\Assembly-CSharp.dll` bằng `Tool\Unity\Mono\dnSpy\dnSpy.exe` (chạy `de4dot.exe` trước nếu bị obfuscate).
- **Godot (`GDRE Tools`)**:
  - Chạy `Tool\Godot\GDRE_tools\gdre_tools.exe --recover-all GameName.pck --output-dir ./extracted` để lấy `.gd`, `.tscn`, `.tres`. Đặt file `.gd` đã chỉnh sửa cạnh `.exe` để nạp ưu tiên mà không cần biên dịch lại.
- **Java (`jadx`)**:
  - Giải dịch `jadx -d output_dir GameName.jar`; xem [`Java_Swing_Javassist_Modding/SKILL.md`](../Java_Swing_Javassist_Modding/SKILL.md) để vá bytecode bằng Javassist.

---

> **Khi Dumper Thất Bại / Metadata hoặc `.pck`/`.pak` Bị Mã Hóa / Stripped Binary**: Kích hoạt ngay **Thang Leo Thang 4 Nấc & Ghidra Headless (`analyzeHeadless`)** tại [`Reverse_Engineering_Offsets/references/ghidra-headless-escalation.md`](../Reverse_Engineering_Offsets/references/ghidra-headless-escalation.md) và cẩm nang lỗi theo Engine tại [`Reverse_Engineering_Offsets/references/engine-modding-playbooks.md`](../Reverse_Engineering_Offsets/references/engine-modding-playbooks.md).

---

## 2. Hard Gate 3 Lớp Chống Lệch Offset & Nạp Ghidra

1. **Layer 1 — Static Evidence hoặc Resolve-Once at Init**:
   - Lưu bản dump vào `dump\v{version}\` và ưu tiên thiết kế **Resolve-Once at Init** (`il2cpp_class_get_field_from_name`, `UE4SS FindPropertyByName`, startup AOB scan) để né lệ thuộc raw offset cứng mà vẫn đạt `0` overhead mỗi frame.
   - *(Khi cần RE sâu / Native C++)*: Kết nối Ghidra MCP (`connect_instance`), nạp `ghidra.py` (Il2CppDumper) hoặc `SDK.hpp`, trích xuất chính xác **RVA** (không nhầm với File Offset) và **AOB Signature**.
2. **Layer 2 — Contract Lock (`OFFSETS_DICTIONARY.md` + `static_assert`)**:
   - Ghi toàn bộ offset đã trích xuất vào `docs/offsets/OFFSETS_DICTIONARY.md` kèm cột `Evidence Status` (`Observed` / `Inferred`), `Module + RVA`, `AOB Signature`, và ghi chú ABI (VD: `includes Il2CppObject +0x10`).
   - Sinh sẵn `offsets.hpp` / `offsets.rs` kèm `static_assert(offsetof(Struct, field) == 0x...)` (hoặc `const_assert!` trên Rust) để khóa layout ngay từ lúc biên dịch.
3. **Layer 3 — Phase-0 Read-Only Live Memory Probe (Gate B — Bắt buộc cho Track A/B/D)**:
   - Viết & chạy 1 bước thăm dò **Read-Only** tối giản (dùng `ghidra` debugger MCP `debugger_read_memory` hoặc CLI probe ~30 dòng kết nối vào PID game đang mở) in ra các giá trị trực quan trên RAM (VD: HP, Gold, Tọa độ, Tên nhân vật) + hex dump 64 bytes lân cận.
   - **Gate B**: Dừng xác nhận với User xem giá trị Probe in ra có khớp 100% với game đang chạy không. Chỉ khi khớp 100% mới chuyển trạng thái sang **`Observed`** và chuyển sang [`/mod-create`](../mod-create/SKILL.md). (Track C Source Patch không dùng memory offset được phép đi thẳng sang `/mod-create`).
