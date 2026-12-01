---
name: mod-plan
description: >-
  Phân tích cấu trúc game (Engine Fingerprinting), nhận diện Anti-Cheat, đánh giá
  nhánh kiến trúc (Track A/B/C/D qua AC_Bypass_Strategy) và lập kế hoạch quét AOB
  Signature (chưa viết code).
---

# /mod-plan — Game Modding Architecture, Recon & Performance Planning

> **Skill Navigation**: [`/mod-master`](../mod-master/SKILL.md) (End-to-End `/goal` + Swarm) | `/mod-plan` ➔ [`/mod-dump`](../mod-dump/SKILL.md) ➔ [`/mod-create`](../mod-create/SKILL.md) ➔ [`/mod-test`](../mod-test/SKILL.md) ➔ [`/mod-debug`](../mod-debug/SKILL.md) ➔ [`/handover`](../handover/SKILL.md)

## CRITICAL RULES
1. **NO CODE WRITING**: Giai đoạn này chỉ phân tích tĩnh/động, tra cứu cộng đồng và lập kế hoạch kiến trúc.
2. **DUAL-TRACK + PERFORMANCE FIRST**: Không mặc định chọn External hay Framework nặng. Sau khi định danh Engine & AC ở §1–§3, bắt buộc đọc [`AC_Bypass_Strategy`](../AC_Bypass_Strategy/SKILL.md) và đánh giá chi phí **FPS / Frame-time Overhead**.
3. **OpSec First**: Luôn lên kế hoạch kiểm thử trên môi trường cô lập / tài khoản phụ nếu có AC.

---

## 0. Project Initialization Check (NEW PROJECT ONLY)
- Kiểm tra đã có thư mục gốc dự án chưa (VD: `D:\Modding\Trainer\{GameName}\`, hỏi xác nhận đường dẫn với User nếu tạo mới).
- Nếu chưa có cấu trúc chuẩn → đọc [`Project_Architecture_Scaffold`](../Project_Architecture_Scaffold/SKILL.md).

---

## 1. Engine Detection & Tool Routing

| Dấu hiệu file trong thư mục game | Engine | Dumper khuyên dùng | Đường dẫn cục bộ (`D:\Modding\`) |
|---|---|---|---|
| `GameAssembly.dll` + `global-metadata.dat` | **Unity IL2CPP** | `Il2CppDumper` / `Cpp2IL` | `Tool\Unity\IL2CPP\Il2CppDumper\` / `Cpp2IL\` |
| `Assembly-CSharp.dll` (không có GameAssembly) | **Unity Mono** | `de4dot` (nếu rối) → `dnSpy` | `Tool\Unity\Mono\dnSpy\` |
| `UE4Game-*.pak` / `*.utoc` + `*.ucas` | **Unreal Engine 4/5** | `Dumper-7` / `UE4SS` | `Tool\UnrealEngine\Dumper-7\` / `UE4SS\ue4ss\` |
| `*.pck` + `godot.exe` / `libGDScript` | **Godot** | `GDRE Tools` | `Tool\Godot\GDRE_tools\` |
| `*.jar` | **Java** | `jadx` + `Javassist` | Xem [`Java_Swing_Javassist_Modding`](../Java_Swing_Javassist_Modding/SKILL.md) |
| `resources\app.asar` / `nw.exe` / `renpy` | **Electron / RPG Maker / Ren'Py** | `static-binary-triage` / `asar` / `unrpyc` | Track C Source Patch trực tiếp |
| Native `.exe` (C++/Rust, không có dấu hiệu trên) | **Custom / Native C++** | `Ghidra MCP` + `x64dbg` + `ReClass.NET` | `Tool\StaticAnalysis\Ghidra\` |

- **Công cụ bổ trợ đa Engine**: `Ghidra` (`Tool\StaticAnalysis\Ghidra\`), `ghidra-mcp` (`connect_instance`), `x64dbg` (`Tool\Memory_Analysis\x64dbg\`), `ReClass.NET`, `SystemInformer`, `frida-env` (`Tool\_Universal\frida-env\`).
- **Thứ tự ưu tiên bắt buộc**: `Engine Detection → Community Intel Recon (§1.5) → Source Recovery / SDK Dumper → Resolve-Once Init / Runtime AOB Scan → Ghidra Headless / MCP RE → Live HWBP / Frida` (chi tiết thang leo thang & từng engine tại [`Reverse_Engineering_Offsets/references/`](../Reverse_Engineering_Offsets/references/ghidra-headless-escalation.md)).
- Nếu mục tiêu lớn cần rà nhiều tầng cùng lúc (Ghidra tĩnh + Network/Crypto + SDK), cân nhắc bật `/orchestrate` (Native Swarm).

---

## 1.5 Lightweight Community Intel Recon (MCP-Optional + Anti-Pasta Gate)
Trước khi dịch ngược từ con số 0 (nhất là game AAA/phổ biến), thực hiện **1 lượt `search_web` ngắn** (hoặc dùng UnknownCheats MCP nếu có cài sẵn) tìm trên GitHub/UnknownCheats/FearLess:
1. Kiểm tra game có bảo vệ dumper đặc thù không (mã hóa `GNames`/`FNamePool`, `global-metadata.dat`, `CR3` shuffle, custom XOR).
2. Kiểm tra thông tin AC/detection mới nhất và áp dụng **Anti-Pasta & Detection Freshness Gate** ([`AC_Bypass_Strategy §5.5`](../AC_Bypass_Strategy/SKILL.md)): lọc theo ngày đăng, đọc reply cuối xem đã bị `Detected/Patched` chưa, **chỉ trích xuất nguyên lý** và gắn nhãn **`Inferred`** cho mọi offset/struct tìm thấy từ cộng đồng.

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

## 3. Anti-Cheat Assessment & ToT Track Evaluation

1. **Nhận diện AC Binary**: Kiểm tra tiến trình/driver của `EasyAntiCheat` (`EasyAntiCheat.sys`), `BattlEye` (`BEDrv.sys`), `Vanguard` (`vgk.sys`), `nProtect` (`npggsvc.sys`), `VAC` (`steamclient.dll`), `FairFight` (server-side), hoặc `None`.
2. **Nạp Playbook Chiến lược**: Đọc [`AC_Bypass_Strategy/SKILL.md`](../AC_Bypass_Strategy/SKILL.md) để chọn **Track (A/B/C/D)** + **Stealth Level (L1–L7)**.
3. **Đánh giá Ma trận Tree of Thoughts (ToT)**: Chấm điểm các nhánh ứng viên (Track C Source Patch vs Track B Minimal Native DLL / Light Framework vs Track A External Batch-Read) theo **4 trục**: *Performance Impact (FPS/Frame-time)*, *Stealth/AC Risk*, *Technical Complexity*, *Maintenance Overhead* và chọn nhánh tối ưu nhất.

---

## 4. Xuất Kế Hoạch (`docs/PLAN-{game-name}.md`) — Gate A Artifact
Ghi rõ các mục bắt buộc sau để làm Hợp đồng cho `/mod-master` & `/goal`:
- **Engine, Dumper & Community Intel Summary** (`Observed` vs `Inferred`).
- **Track + Stealth Level + Performance Budget** (VD: `< 0.2ms/frame`, Zero Lookup in Hot Paths, Batch-Read RPM / Resolve-Once at Init).
- **Danh sách Target Offsets / Functions / AOB Signatures** cần trích xuất & kiểm chứng.
- **Obligation Checklist** (danh sách tính năng cam kết hoàn thành 100%) & **Swarm Tier Decision** (`Tier 0 <= 5 files` vs `Tier 2 Native Swarm > 5 files`).
- **Gate A**: Chờ User duyệt kế hoạch trước khi sang [`/mod-dump`](../mod-dump/SKILL.md) (trừ khi User kích hoạt `[auto]` trong `/mod-master`).
