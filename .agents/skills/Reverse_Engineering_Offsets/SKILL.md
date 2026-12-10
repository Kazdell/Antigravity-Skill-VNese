---
name: Reverse_Engineering_Offsets
description: "Zero-Drift Offset: 3-Layer Gate, Engine ABI x64, Phase-0 Probe, Zword MCP & dumpers. T: tìm offset, AOB, RE."
---

# REVERSE ENGINEERING & ZERO-DRIFT OFFSETS

> **Action Skills**: [`/mod-master`](../mod-master/SKILL.md) | [`/mod-plan`](../mod-plan/SKILL.md) | [`/mod-dump`](../mod-dump/SKILL.md) | [`/mod-debug`](../mod-debug/SKILL.md)
> **References (Load On-Demand)**:
> - [`references/engine-modding-playbooks.md`](./references/engine-modding-playbooks.md) — Unity/Godot/UE/Native/Web-Electron/Save Editor playbooks.
> - [`references/dumpers-and-ct-translation.md`](./references/dumpers-and-ct-translation.md) — AOB scanner C++, Dumper-7/UE4SS/Il2CppDumper/Cpp2IL, xử lý dumper bị bảo vệ & dịch `.CT` sang C++.
> - [`references/zword-static-re-escalation.md`](./references/zword-static-re-escalation.md) — Thang leo thang 4 nấc & Zword MCP/CLI (Ghidra GUI fallback).

---

## 1. Zero-Drift 3-Layer Offset Protocol (BẮT BUỘC)

**CẤM** tính nhẩm struct padding bằng mắt hoặc copy offset từ forum chưa kiểm chứng.

1. **Layer 1 — Resolve-Once at Init hoặc Static Evidence**:
   - **Ưu tiên**: Resolve offset/method **1 lần lúc Init** (`il2cpp_class_get_field_from_name`, `mono_class_get_field_from_name`, UE4SS `FindPropertyByName`, hoặc startup AOB scan) rồi cache số nguyên/con trỏ.
   - **Static Evidence**: Trích trực tiếp từ `dump.cs`, `SDK.hpp`, hoặc **`Zword MCP`** (`compact_evidence: true`). Mọi offset từ web/forum giữ nhãn **`Inferred`**.
2. **Layer 2 — Compile-Time Layout Lock (`static_assert`)**:
   ```cpp
   struct PlayerData {
       uint8_t pad_0000[0x10]; // Il2CppObject header (klass + monitor)
       float   health;         // 0x10
       float   maxHealth;      // 0x14
   };
   static_assert(offsetof(PlayerData, health) == 0x10, "Offset mismatch: health");
   ```
3. **Layer 3 — Phase-0 Read-Only Live Probe**:
   - **BẮT BUỘC** trước khi viết UI/Hooks (Track A/B): chạy `src\Probe\phase0_probe.cpp` (tự sinh bởi `templates/new-mod.ps1`) hoặc `x64dbg`/`ReClass.NET` đọc giá trị thật + 64B hex dump. Chỉ nâng nhãn **`Observed`** sau khi khớp HUD game đang chạy.

---

## 2. Engine ABI & Memory Layout Cheat Sheet (x64 Windows)

- **Coordinate Discipline**: Không bao giờ nhầm **File Offset** với **RVA** (`RuntimeVA = ModuleBase + RVA`). Luôn ghi **RVA + AOB** vào `OFFSETS_DICTIONARY.md`.
- **RIP-Relative x64**: Với `mov rax, [rip + disp32]` (`48 8B 05 ?? ?? ?? ??`), tính `TargetVA = InstrAddr + 7 + *(int32_t*)(InstrAddr + 3)`.

| Engine / Type | Memory Layout (x64) | Bẫy Drift Thường Gặp |
|---|---|---|
| **IL2CPP `Il2CppObject`** | `+0x00` `klass*`, `+0x08` `monitor*`, **`+0x10` field đầu** | Quên `+0x10` lệch toàn bộ 16B (`dump.cs` đã cộng sẵn `+0x10`). |
| **IL2CPP `System.String`** | `+0x10` `int32_t length`, **`+0x14` UTF-16LE `chars[]`** | Không phải C-string tại `+0x00`. |
| **IL2CPP `Il2CppArray`** | `+0x18` `uintptr_t max_length`, **`+0x20` `elements[0]`** | Phần tử đầu ở `+0x20` (sau bounds `+0x10` & length `+0x18`). |
| **IL2CPP `List<T>`** | `+0x10` `Il2CppArray* _items`, `+0x18` `int32_t _size` | Dereference `_items`, rồi `+0x20` để tới phần tử 0. |
| **UE4/5 `UObject`** | `+0x00` `vtable*`, `+0x08` `Flags`, `+0x0C` `Index`, `+0x10` `Class*`, `+0x18` `FName` | `FName` = `0x08` hoặc `0x0C`; UE5 `FVector` dùng `double` 64-bit. |
| **UE4/5 `TArray<T>`** | `+0x00` `T* Data`, `+0x08` `int32_t Count`, `+0x0C` `int32_t Max` | Kiểm tra `Data != nullptr && Count > 0 && Count < cap`. |
| **Native C++ (MSVC)** | `+0x00` `vtable*` (nếu có virtual), natural 8B alignment | Chỉ dùng `#pragma pack` khi đã chứng minh bằng Zword (`read_class`/`decompile`) hoặc ReClass. |

---

## 3. Thang Công Cụ Chuẩn (`D:\Modding\Tool\`)

1. **SDK Dump trước**: `Il2CppDumper` / `Cpp2IL` (Unity IL2CPP), `dnSpy` (Unity Mono), `Dumper-7` / `UE4SS` (UE4/5), `GDRE Tools` (Godot).
2. **Static RE (Agent Primary)**: `Zword MCP` (`zword-mcp --tools compact`) / `zword.exe` (`Tool\StaticAnalysis\zword\`) — lần xref chuỗi (`find_string`), RTTI/vtable (`read_class`), decompile kèm byte gốc (`decompile` + `compact_evidence: true`), rút RVA + AOB (`instructions_at`, `search_instructions`). *(Ghidra GUI `Tool\StaticAnalysis\Ghidra\` dành cho User tự mở khi cần RE tương tác).*
3. **Dynamic RE**: `x64dbg` (Hardware Breakpoint on Write tìm `mov [rcx + off], reg`) + `ReClass.NET` dựng struct.
4. **Dịch `.CT` sang C++**: Đảo ngược thứ tự `<Offset>` XML và ưu tiên bắt return value ở prologue thay vì viết lại vòng lặp Assembly (chi tiết ở `references/dumpers-and-ct-translation.md`).
