# SDK Dumpers, Dumper Protections & Cheat Engine (.CT) Translation

> Nạp on-demand từ [`../SKILL.md`](../SKILL.md) khi cần hướng dẫn chi tiết chạy `Dumper-7`/`UE4SS`/`Il2CppDumper`/`Cpp2IL`, xử lý dumper bị bảo vệ, hoặc chuyển đổi bảng Cheat Engine `.CT` sang C++.

---

## 1. C++ External AOB Pattern Scanner

```cpp
#include <windows.h>
#include <vector>

bool CompareByteArray(const BYTE* pData, const BYTE* bMask, const char* szMask) {
    for (; *szMask; ++szMask, ++pData, ++bMask) {
        if (*szMask == 'x' && *pData != *bMask) return false;
    }
    return (*szMask) == '\0';
}

uintptr_t FindPatternExternal(HANDLE hProcess, uintptr_t startAddress, DWORD size, const BYTE* signature, const char* mask) {
    std::vector<BYTE> buffer(size);
    SIZE_T bytesRead = 0;
    if (!ReadProcessMemory(hProcess, reinterpret_cast<LPCVOID>(startAddress), buffer.data(), size, &bytesRead)) return 0;
    const size_t maskLen = strlen(mask);
    if (bytesRead < maskLen) return 0;
    for (size_t i = 0; i <= bytesRead - maskLen; ++i) {
        if (CompareByteArray(&buffer[i], signature, mask)) return startAddress + i;
    }
    return 0;
}
```

---

## 2. Automated SDK Dumping (Local `D:\Modding\Tool\`)

| Engine | Tool & Path | Cơ chế & Bước chạy nhanh |
|---|---|---|
| **UE4 / UE5 (SDK)** | `Tool\UnrealEngine\Dumper-7\Dumper-7.dll` | Vào menu chính -> Inject `Dumper-7.dll` bằng System Informer -> chờ 5–10s lấy `SDK.hpp` + `NameArray.hpp`. |
| **UE4 / UE5 (Live/Lua)** | `Tool\UnrealEngine\UE4SS\ue4ss\` (`dev\ue4ss\` để debug) | Chép vào `Binaries\Win64\` (`dwmapi.dll` proxy) -> bấm `F10` mở console; dùng `MapGenBP` dump Blueprint layout. |
| **Unity IL2CPP** | `Tool\Unity\IL2CPP\Il2CppDumper\` | Truyền `GameAssembly.dll` + `global-metadata.dat` -> xuất `dump.cs`, `script.json`, `il2cpp.h` + `ghidra.py`. |
| **Unity IL2CPP (Obfuscated)** | `Tool\Unity\IL2CPP\Cpp2IL\` | Dùng khi `dump.cs` bị Beebyte đổi tên (`a`, `b`, `aaa`) -> khôi phục IL & suy luận tên theo ngữ cảnh. |

---

## 3. Xử Lý Dumper Bị Bảo Vệ (Offline / Research Lab)

| Triệu chứng | Nguyên nhân | Hướng xử lý chuẩn |
|---|---|---|
| **UE: `FName` ra chuỗi rác/trống** | `GNames` / `FNamePool` bị XOR/rotate | Dùng **Zword MCP** (`find_string {"text":"None"}` -> `xrefs` -> `decompile` kèm `compact_evidence: true`) tìm hàm giải mã -> patch `NameEncryption.cpp` của Dumper-7. |
| **UE: Offset toàn `0x0`** | `GUObjectArray` bị xáo trộn/đổi stride | Dùng x64dbg đặt breakpoint `FUObjectArray::AllocateUObjectIndex` -> lấy base & stride thật. |
| **IL2CPP: `Il2CppDumper` crash / file rỗng** | `global-metadata.dat` bị mã hóa trên đĩa | Cho game chạy vào menu chính -> dump vùng nhớ metadata đã giải mã bắt đầu bằng magic `AF 1B B1 FA` từ RAM -> nạp vào `Il2CppDumper`. |
| **IL2CPP: Tên class/method rối (`a`/`b`)** | Beebyte / custom obfuscator | Chuyển sang `Cpp2IL` hoặc kết hợp **Zword MCP** (`find_string` / `xrefs` / `decompile`). |

---

## 4. Dịch Cheat Engine (`.CT`) Sang C++ — 2 Bẫy Kinh Điển

1. **Bẫy Đảo Ngược Thứ Tự Offset (Offset Order Trap):**
   - Trong `.CT` XML, `<Offset>` đầu tiên được áp dụng **CUỐI CÙNG** trong C++; `<Offset>` cuối cùng áp dụng **ĐẦU TIÊN** vào Base Pointer.
   - Ví dụ XML `[10, 78]` -> C++: `SafeReadPtr(SafeReadPtr(Base + 0x78) + 0x10)`.
2. **Bẫy Prologue Hook vs Internal Hook:**
   - Script CE thường hook giữa hàm (`Func+0x31`) để lấy register cục bộ; MinHook C++ hook ở prologue (`+0`). Không tự viết lại vòng lặp Assembly — hãy gọi hàm gốc rồi bắt **Return Value** (hoặc return-value spoof nếu hàm trả về kiểu nguyên thủy `int`/`bool`).
