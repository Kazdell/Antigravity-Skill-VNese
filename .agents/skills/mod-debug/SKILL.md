---
name: mod-debug
description: >-
  Phân tích lỗi crash (0xC0000005 Access Violation, lệch struct alignment, lỗi
  DLL injection/hook/BSOD) và khôi phục nhanh Offset qua AOB Signature sau khi
  game cập nhật.
---

# /mod-debug — Offset Drift, Performance & Crash Diagnostics

> **Skill Navigation**: [`/mod-master`](../mod-master/SKILL.md) | [`/mod-plan`](../mod-plan/SKILL.md) ➔ [`/mod-dump`](../mod-dump/SKILL.md) ➔ [`/mod-create`](../mod-create/SKILL.md) ➔ [`/mod-test`](../mod-test/SKILL.md) ➔ `/mod-debug` ➔ [`/handover`](../handover/SKILL.md)

## CRITICAL RULES
1. **Evidence-First (No Blind Patching)**: Luôn theo chuỗi CoT (`Symptom → 2+ Hypotheses → Probe/Hex Dump Evidence → Root-Cause Fix`).
2. **Pointer & Handle Validation**: Luôn kiểm tra con trỏ `!= 0`, trang nhớ đã commit (`VirtualQueryEx`), và `hProcess` hợp lệ (`ERROR_PARTIAL_COPY = 299` báo hiệu đọc vùng chưa commit).
3. **Compile-Time Struct Alignment**: Mọi bản sửa struct phải khóa lại bằng `static_assert(offsetof(...))` (C++) / `const_assert!` (Rust) và lưu AOB Signature vào `OFFSETS_DICTIONARY.md`.

---

## 1.5 Offset-Drift Diagnostic Checklist (Ưu tiên kiểm tra khi đọc ra giá trị rác / `0`)

Kiểm tra theo đúng thứ tự 4 nguyên nhân phổ biến nhất:
1. **Nhầm RVA vs File Offset vs ASLR Base**: Xác nhận địa chỉ cộng với `ModuleBase` trong RAM là **RVA** (không phải file offset trên đĩa).
2. **Thiếu Engine Object Header**: Đối chiếu [`Reverse_Engineering_Offsets §0`](../Reverse_Engineering_Offsets/SKILL.md) — Unity IL2CPP thiếu `Il2CppObject +0x10` / `Il2CppArray +0x20`, `List<T>._items + 0x20`, hoặc UE4/5 `FName` size (`0x08` vs `0x0C`), C++ thiếu `vtable* +0x00`.
3. **Đảo Ngược Pointer Chain hoặc Stale Pointer**: Kiểm tra thứ tự `<Offset>` từ CE `.CT` XML (cuối XML áp dụng trước); kiểm tra con trỏ có bị giải phóng khi chuyển màn/load save không.
4. **Live Hex-Dump Evidence**: Dùng Phase-0 Probe CLI hoặc `ghidra` debugger MCP (`debugger_read_memory`) dump **64–128 bytes hex** quanh địa chỉ gốc để tìm chính xác vị trí giá trị thật thay vì đoán mò.

---

## 1. Cây Quyết Định Khôi Phục Offset Sau Khi Game Update

Thực hiện đúng thứ tự, dừng ngay tại bước đầu tiên thành công:
1. **Bước 1 — Tra `OFFSETS_DICTIONARY.md`**: Nếu có sẵn AOB Signature -> sang Bước 2/3; nếu chưa có -> sang Bước 4.
2. **Bước 2 — Chạy Lại Dumper (`/mod-dump`)**: Dump bản game mới (`Il2CppDumper` / `Dumper-7`). Nếu offset không đổi thì lỗi nằm ở chuỗi con trỏ (pointer chain).
3. **Bước 3 — Quét Lại Bằng AOB Scanner**: Dùng AOB Signature đã lưu quét trên binary mới (xem [`Reverse_Engineering_Offsets/SKILL.md`](../Reverse_Engineering_Offsets/SKILL.md)). Nếu khớp -> trích xuất offset mới & cập nhật phiên bản trong từ điển.
4. **Bước 4 — Ghidra Headless / Ghidra MCP RE (Khi hàm bị viết lại hoặc strip)**: Dùng `analyzeHeadless -process <bin> -noanalysis -postScript ...` (hoặc Ghidra MCP `connect_instance`) theo playbook [`ghidra-headless-escalation.md`](../Reverse_Engineering_Offsets/references/ghidra-headless-escalation.md) để quét lại xref chuỗi/hằng số/RTTI/vtable, lấy RVA mới và sinh AOB Signature mới. Nếu lỗi đặc thù engine (UE5 double FVector, Godot AES `.pck`, Unity encrypted metadata), đối chiếu [`engine-modding-playbooks.md`](../Reverse_Engineering_Offsets/references/engine-modding-playbooks.md).

---

## 2. Chẩn Đoán Nhanh Lỗi Track B (Internal DLL) & Track D (Kernel)

- **Inject treo / không vào `DllMain`**: AC chặn `CreateRemoteThread` (chuyển sang Thread Hijack / Manual Map và gọi tay `DllMain(DLL_PROCESS_ATTACH)`).
- **Crash ngay khi bật Hook**: Xác minh địa chỉ hàm bằng `x64dbg` trước khi enable; luôn dùng `MinHook` thay vì tự viết trampoline thủ công; gọi `mono_thread_attach()` nếu chạm Mono API từ luồng lạ.
- **DX Overlay không hiện / Crash khi Alt+Tab**: Trì hoãn cài hook `Present` cho tới sau frame đầu tiên và bắt buộc hook `IDXGISwapChain::ResizeBuffers` giải phóng `RenderTargetView` trước khi resize.
- **Kernel BSOD**: Kiểm tra `KeGetCurrentIrql() == PASSIVE_LEVEL` và xác minh `_EPROCESS` còn sống trước `MmCopyVirtualMemory`.

---

## 2.5 Performance Regression Diagnostics (Khi Mod Làm Game Tụt FPS / Khựng)

1. **Hot-Path Lookup Audit (Track B)**: Rà `hkPresent`, `Update()`, `Tick()`, `ProcessEvent` xem có gọi `FindObject`, `GetFullName()`, `il2cpp_resolve_icall`, reflection, hoặc cấp phát `std::string`/`std::vector` mỗi frame không → chuyển sang **Resolve-Once at Init** + O(1) pointer compare.
2. **Syscall & Spin-Loop Audit (Track A)**: Rà vòng lặp `ReadProcessMemory` xem có gọi RPM lẻ từng field không (gộp thành **Batch-Read Struct** 1 lần) và có `sleep_for` + VSync (`glfwSwapInterval(1)`) không.
3. **Render Fast-Exit**: Đảm bảo `hkPresent` thoát ngay trong 1 nhánh `if` khi menu & ESP đang tắt.
- Sau khi khắc phục xong → bắt buộc chạy lại [`/mod-test`](../mod-test/SKILL.md) để xác nhận hết lỗi & FPS ổn định.
