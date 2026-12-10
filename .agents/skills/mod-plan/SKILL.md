---
name: mod-plan
description: "Nhận diện Engine, chọn Template/Track (C/A/B/Save) & lập PLAN (Read-Only). T: plan mod, triage game."
---

# /mod-plan — Game Modding Architecture, Recon & Performance Planning

> **Skill Navigation**: [`/mod-master`](../mod-master/SKILL.md) (End-to-End `/goal` + Swarm) | `/mod-plan` ➔ [`/mod-dump`](../mod-dump/SKILL.md) ➔ [`/mod-create`](../mod-create/SKILL.md) ➔ [`/mod-test`](../mod-test/SKILL.md) ➔ [`/mod-debug`](../mod-debug/SKILL.md) ➔ [`/handover`](../handover/SKILL.md)

## CRITICAL RULES
1. **NO CODE WRITING**: Giai đoạn này chỉ phân tích tĩnh/động, tra cứu cộng đồng và lập kế hoạch kiến trúc.
2. **DUAL-TRACK + PERFORMANCE FIRST**: Không mặc định chọn External hay Framework nặng. Sau khi định danh Engine & AC ở §1–§3, bắt buộc đọc [`AC_Bypass_Strategy`](../AC_Bypass_Strategy/SKILL.md) và đánh giá chi phí **FPS / Frame-time Overhead**.
3. **OpSec First**: Luôn lên kế hoạch kiểm thử trên môi trường cô lập / tài khoản phụ nếu có AC.

---

## 0. Project Initialization Check (NEW PROJECT ONLY)
- Kiểm tra đã có thư mục dự án trong `D:\Modding\mods\{GameName}\` chưa.
- Nếu tạo mới → chọn Engine Template tương ứng ở §1 để chạy 1 lệnh `D:\Modding\templates\new-mod.ps1 -Name "{GameName}" -Engine "<template>"` (chi tiết cấu trúc tại [`Project_Architecture_Scaffold`](../Project_Architecture_Scaffold/SKILL.md)).

---

## 1. Engine Detection, Template & Tool Routing

| Dấu hiệu file trong thư mục game | Engine | Template (`new-mod.ps1 -Engine`) | Dumper / Tool (`D:\Modding\Tool\`) |
|---|---|---|---|
| `GameAssembly.dll` + `global-metadata.dat` | **Unity IL2CPP** | `unity/il2cpp-native` | `Unity\IL2CPP\Il2CppDumper\` / `Cpp2IL\` |
| `Assembly-CSharp.dll` (không có GameAssembly) | **Unity Mono** | `unity/mono-bepinex` | `Unity\Mono\dnSpy\` / `de4dot` |
| `UE4Game-*.pak` / `*.utoc` + `*.ucas` | **Unreal Engine 4/5** | `unreal/ue4ss-lua` | `UnrealEngine\Dumper-7\` / `UE4SS\` |
| `*.pck` + `godot.exe` / `libGDScript` | **Godot 3/4** | `godot/pck-patch` | `Godot\GDRE_tools\` |
| `*.jar` | **Java / LWJGL** | `java/javassist-patch` | `jadx` + `Javassist` |
| `resources\app.asar` / `nw.exe` / `www\js\` | **Electron / NW.js / RPG Maker** | `web-electron/js-asar-patch` | `@electron/asar` / DevTools F12 |
| Native `.exe` (C++/Rust, không dấu hiệu trên) | **Custom / Native C++** | `native/external-cpp` hoặc `native/internal-cpp` | `StaticAnalysis\zword\` (`zword-mcp`) + `x64dbg` + `ReClass.NET` *(Ghidra GUI fallback)* |
| Chỉ cần sửa file save offline | **Save Editor** | `save-editor/universal-py` | Python 3 stdlib (JSON/Base64/Gzip/SQLite) |

- **Công cụ bổ trợ đa Engine**: `Zword` (`Tool\StaticAnalysis\zword\`, `zword-mcp` — Agent primary), `Ghidra GUI` (`Tool\StaticAnalysis\Ghidra\` — User interactive fallback), `x64dbg` (`Tool\Memory_Analysis\x64dbg\`), `ReClass.NET`, `SystemInformer`, `frida-env` (`Tool\_Universal\frida-env\`).
- **Thứ tự ưu tiên bắt buộc**: `Engine Detection → Community Intel Recon (§1.5) → Source Recovery / SDK Dumper → Resolve-Once Init / Runtime AOB Scan → Zword MCP / CLI Static RE → Live HWBP / Frida` (chi tiết thang leo thang & từng engine tại [`Reverse_Engineering_Offsets/references/`](../Reverse_Engineering_Offsets/references/zword-static-re-escalation.md)).
- Nếu mục tiêu lớn cần rà nhiều tầng cùng lúc (Zword tĩnh + Network/Crypto + SDK), cân nhắc bật `/orchestrate` (Native Swarm).

---

## 1.5 Lightweight Community Intel Recon (MCP-Optional + Anti-Pasta Gate)
Trước khi dịch ngược từ con số 0 (nhất là game AAA/phổ biến), thực hiện **1 lượt `search_web` ngắn** (hoặc dùng UnknownCheats MCP nếu có cài sẵn) tìm trên GitHub/UnknownCheats/FearLess:
1. Kiểm tra game có bảo vệ dumper đặc thù không (mã hóa `GNames`/`FNamePool`, `global-metadata.dat`, `CR3` shuffle, custom XOR).
2. Kiểm tra thông tin bảo vệ mới nhất và áp dụng **Anti-Pasta, Anti-Hype & Evidence Hygiene Gate** ([`AC_Bypass_Strategy §5`](../AC_Bypass_Strategy/SKILL.md)): lọc theo ngày đăng, kiểm chứng phần cứng/OS, **chỉ trích xuất nguyên lý** và gắn nhãn **`Inferred`** cho mọi offset/struct tìm thấy từ cộng đồng.

---

## 2. Offsets & AOB Signature Hunting Strategy

1. **AOB Hex Signature Storage (Bắt buộc chống gãy sau update)**:
   Lưu vào `OFFSETS_DICTIONARY.md` hoặc `offsets.hpp` (chi tiết kỹ thuật xem [`Reverse_Engineering_Offsets`](../Reverse_Engineering_Offsets/SKILL.md)):
   ```markdown
   ## [Offset Name]
   - **Offset Value**: `0x48`
   - **AOB Signature**: `48 8B 05 ?? ?? ?? ?? 48 85 C0 74 ?? 48 8B 40`
   - **Wildcard Mask**: `xxx????xxxxxxxx`
   - **Instruction context**: `mov rax, [rip + ???]`
   - **Module & Version**: `GameAssembly.dll` (`vX.Y.Z`)
   ```
2. **Offset Validation Checklist**: Đặt hardware breakpoint bằng `x64dbg` -> kích hoạt hành động trong game -> đối chiếu trực tiếp trên `ReClass.NET` -> ghi ngay AOB vào từ điển.

---

## 3. Anti-Cheat / Anti-Tamper Assessment & ToT Track Evaluation

1. **Nhận diện Protection Binary**: Kiểm tra tiến trình/driver của AC online (`EasyAntiCheat`, `BattlEye`, `Vanguard`, `FACEIT`, `EA Javelin`, `VAC`) hoặc Anti-Tamper offline (`Denuvo`, `VMProtect`, `IL2CPP enc`, `None`).
2. **Nạp Playbook Chiến lược**: Đọc [`AC_Bypass_Strategy/SKILL.md`](../AC_Bypass_Strategy/SKILL.md). Nếu là game Multiplayer Online có AC → dừng nhánh viết mod, chỉ dùng [`modern-ac-architecture-2026.md`](../AC_Bypass_Strategy/references/modern-ac-architecture-2026.md) để phân tích kiến trúc phòng thủ.
3. **Đánh giá Ma trận Tree of Thoughts (ToT — Offline Modding)**: Chấm điểm các nhánh ứng viên (**Save Editor** vs **Track C Source Patch** vs **Track B Internal DLL/Framework nhẹ** vs **Track A External Batch-Read**) theo **3 trục**: *Performance Impact (FPS/Frame-time)*, *Technical Complexity*, *Maintenance Overhead* và chọn Template tương ứng.

---

## 4. Xuất Kế Hoạch (`docs/PLAN-{game-name}.md`) — Gate A Artifact
Ghi rõ các mục bắt buộc sau để làm Hợp đồng cho `/mod-master` & `/goal`:
- **Engine, Template (`new-mod.ps1`), Dumper & Community Intel Summary** (`Observed` vs `Inferred`).
- **Track (C / A / B / Save Editor) + Performance Budget** (VD: `< 0.5ms/frame`, Zero Lookup in Hot Paths, Batch-Read RPM / Resolve-Once at Init).
- **Danh sách Target Offsets / Functions / AOB Signatures** cần trích xuất & kiểm chứng.
- **Obligation Checklist** (danh sách tính năng cam kết hoàn thành 100%) & **Swarm Tier Decision** (`Tier 0 <= 5 files` vs `Tier 2 Native Swarm > 5 files`).
- **Gate A**: Chờ User duyệt kế hoạch trước khi sang [`/mod-dump`](../mod-dump/SKILL.md) (trừ khi User kích hoạt `[auto]` trong `/mod-master`).
