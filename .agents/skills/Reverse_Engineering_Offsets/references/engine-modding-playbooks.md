# Game Engine Modding & Troubleshooting Playbooks

> Nạp đúng mục theo Engine đã nhận diện ở [`/mod-plan`](../../mod-plan/SKILL.md) hoặc [`/mod-dump`](../../mod-dump/SKILL.md). Tuyệt đối không nạp lan man toàn bộ mọi engine nếu game chỉ dùng 1 engine.

---

## 0. Quy Ước Auto-Detect Đường Dẫn Công Cụ (Portable Across Machines)

Không giả định cứng 1 ổ đĩa cố định; luôn dò công cụ theo thứ tự:
1. Biến môi trường `$env:MODDING_TOOLS` (nếu đã thiết lập, VD `D:\Modding\Tool`).
2. Lệnh có sẵn trên `PATH` (`gdre_tools`, `jadx`, `frida`, `analyzeHeadless`).
3. Thư mục `tools/` nội bộ dự án hoặc hỏi người dùng đường dẫn 1 lần nếu thiếu.

---

## 1. Unity — IL2CPP & Mono

### 1.1 Nhận Diện & Chọn Đường Đi Nhanh
- **Unity Mono** (`<Game>_Data\Managed\Assembly-CSharp.dll`, không có `GameAssembly.dll`):
  - **Ưu tiên Track C (Source/IL Patch hoặc BepInEx 5 + Harmony)**: không cần giữ raw memory offset, chịu cập nhật rất tốt.
  - Nếu bị obfuscate (`a`, `b`, tên Unicode) → chạy `de4dot` trước khi mở `dnSpy` / `ILSpy`.
- **Unity IL2CPP** (`GameAssembly.dll` + `<Game>_Data\il2cpp_data\Metadata\global-metadata.dat`):
  - **Ưu tiên Dump**: `Il2CppDumper` → thu `dump.cs`, `script.json`, `il2cpp.h`.
  - Nếu tên lớp/hàm bị rối (Beebyte) → chạy `Cpp2IL` để phục hồi IL & suy luận tên theo ngữ cảnh.
  - **Ưu tiên Internal Resolve-Once**: dùng `BepInEx 6 (IL2CPP)` / `MelonLoader` hoặc gọi `il2cpp_domain_get` → `il2cpp_class_from_name` → `il2cpp_class_get_field_from_name` **1 lần lúc Init** (0 reflection mỗi frame).

### 1.2 Xử Lý Sự Cố Thường Gặp (Unity)
- **`global-metadata.dat` bị mã hóa / sai magic `AF 1B B1 FA` (`Il2CppDumper` báo lỗi)**:
  1. Kiểm tra file có bị XOR/header tùy biến không (đọc 32 byte đầu bằng `static-binary-triage`).
  2. Chạy game vào menu chính (lúc này Unity đã giải mã metadata trên RAM) → dùng `Scylla` / `GameGuardian` / `Frida` dump vùng nhớ metadata đã giải mã bắt đầu bằng magic `AF 1B B1 FA` (hoặc dump toàn bộ `GameAssembly.dll` + metadata từ RAM).
  3. Chạy lại `Il2CppDumper` trên bản đã dump hoặc chuyển sang **Ghidra Headless** tìm `il2cpp::vm::MetadataLoader::LoadMetadataFile` để xem thuật toán giải mã.
- **Đọc sai toàn bộ field trong struct External (Track A)**:
  - Kiểm tra header `Il2CppObject` (`+0x10`), `System.String` (`+0x10 length`, `+0x14 UTF-16`), `Il2CppArray` (`+0x18 max_length`, `+0x20 elements[0]`), `List<T>` (`+0x10 _items`, `+0x18 _size`, rồi `+0x20`).
- **Crash khi gọi Mono API từ thread phụ**: Bắt buộc gọi `mono_thread_attach(mono_get_root_domain())` trước khi đụng bất kỳ object Mono nào.

---

## 2. Godot (3.x & 4.x)

### 2.1 Nhận Diện & Đường Đi Nhanh
- Dấu hiệu: file `.pck` độc lập hoặc nhúng cuối `.exe` (magic `GDPC`), chuỗi `Godot Engine 3.x` / `4.x`.
- **Ưu tiên Track C (Source Override bằng `GDRE Tools`)**:
  ```powershell
  gdre_tools --headless --recover="path\to\Game.pck" --output-dir=".\extracted"
  ```
  - Chỉnh sửa file `.gd` cần thay đổi rồi đóng gói patch `.pck` (`--pck-create`) hoặc đặt file override theo cấu trúc `res://` / dùng `ProjectSettings.load_resource_pack(...)`.
  - Lưu ý sự khác biệt cú pháp **Godot 3 vs Godot 4**: `@export` vs `export`, `@onready` vs `onready`, `CharacterBody2D/3D` vs `KinematicBody2D/3D`, `StringName` & typed arrays.

### 2.2 Xử Lý Sự Cố Thường Gặp (Godot)
- **`.pck` bị mã hóa AES-256 (`GDRE Tools` báo `encrypted PCK`)**:
  1. Khóa giải mã 32-byte (64 ký tự hex) được biên dịch cứng trong binary chính `Game.exe` (`script_encryption_key`).
  2. Dùng **Ghidra Headless** (xem [ghidra-headless-escalation.md](./ghidra-headless-escalation.md)) tìm xref tới chuỗi `"Can't open encrypted pack-file"` / `FileAccessEncrypted::open_internal` hoặc đọc trực tiếp mảng tĩnh `script_encryption_key` (32 bytes) rồi truyền `--key=<64_hex_chars>` cho `gdre_tools`.
- **Game Godot viết logic lõi bằng C++ (`GDExtension` / `.dll`/`.so`)**:
  - Logic nằm trong thư viện native chứ không nằm trong `.gd` → chuyển sang quy trình Native C++ (Ghidra Headless + AOB + MinHook/External).

---

## 3. Unreal Engine (UE4 & UE5)

### 3.1 Nhận Diện & Đường Đi Nhanh
- Dấu hiệu: `*-Win64-Shipping.exe`, `Content\Paks\*.pak` (UE4) hoặc `*.utoc` + `*.ucas` (UE4.26+/UE5 IoStore).
- **Ưu tiên SDK + Live Scripting**:
  - Inject `Dumper-7.dll` khi đã vào sảnh chính → lấy `SDK.hpp` + `NameArray.hpp`.
  - Với mod gameplay nhanh không cần biên dịch lại: dùng `UE4SS` (`dwmapi.dll` proxy) viết Lua/C++ mod + dùng `FindPropertyByName` lúc Init (0 lookup mỗi tick).

### 3.2 Xử Lý Sự Cố Thường Gặp (Unreal Engine)
- **`Dumper-7` thất bại hoặc không tìm thấy `GWorld` / `GNames` / `GUObjectArray`**:
  1. Xác định đúng version UE (`FNamePool` thay thế `GNames` từ UE4.23+; `FName` có thể 8 bytes hoặc 12 bytes nếu bật `WITH_CASE_PRESERVING_NAME`; UE5 dùng `double` 64-bit cho `FVector`/`FRotator` thay vì `float` 32-bit ở UE4!).
  2. Dùng **Ghidra Headless** tìm các chuỗi anchor kinh điển: `"SeamlessTravel"`, `"GWorld"`, `"ByteProperty"`, `"MulticastInlineDelegateProperty"`, `"ProcessEvent"` để định vị hàm khởi tạo `GUObjectArray` / `FNamePool` và rút RVA + AOB.
- **`.pak` / `.utoc` bị mã hóa AES (cần inspect Blueprint/DataTable bằng FModel)**:
  - Tìm hàm gọi `FAES::DecryptData` trong binary bằng Ghidra Headless hoặc Frida hook vào thời điểm game mount pak để ghi lại khóa AES 32-byte (trong phạm vi nghiên cứu cục bộ).
- **Crash trong `ProcessEvent` hook**: Không bao giờ gọi `GetFullName()` hay cấp phát `std::string` trong `ProcessEvent` (chạy hàng nghìn lần/giây) — so sánh trực tiếp `UFunction*` đã cache lúc Init!

---

## 4. Native C++ / Custom Engine & Java / LWJGL

- **Native C++ (x64 MSVC / MinGW)**:
  - Không có SDK metadata → áp thẳng **Nấc 2 (Ghidra Headless RTTI/vtable/string xref)** + **Nấc 3 (`x64dbg` HWBP on Write + `ReClass.NET` + Phase-0 64B Hex Dump)**.
  - Luôn kiểm tra `#pragma pack` / natural 8-byte alignment và xác nhận `vtable*` ở `+0x00` trước khi viết `static_assert(offsetof(...))`.
- **Java / LWJGL / Swing**:
  - Decompile bằng `jadx`, kiểm tra mapping (nếu bị ProGuard/obfuscate thì đối chiếu theo string/constant/method signature), vá bằng Javassist hoặc Java Agent (`-javaagent:`) — chi tiết tại [`Java_Swing_Javassist_Modding`](../../Java_Swing_Javassist_Modding/SKILL.md).
