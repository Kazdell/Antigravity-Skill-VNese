---
name: AC_Bypass_Strategy
description: "Phân loại AC/Anti-Tamper, Track offline (C/A/B), Anti-Hype & kiến trúc AC 2026. T: anti-cheat, DMA, RDMA."
---

# ANTI-CHEAT ARCHITECTURE & OFFLINE MODDING STRATEGY

> **Khi nào load skill này**: Sau khi [`/mod-plan`](../mod-plan/SKILL.md) hoặc [`/mod-master`](../mod-master/SKILL.md) xác định môi trường bảo vệ (AC / Anti-Tamper) của game mục tiêu.
> **Định vị (Scope)**:
> - **Thực thi Modding/RE**: Tập trung cho **Single-player / Offline / Private-lab** theo 3 hướng sạch (**Track C Source Patch -> Track A External -> Track B Internal DLL**).
> - **Kiến thức AC Game Online (2025–2026)**: Tài liệu hóa ở góc độ **kiến trúc phòng thủ & phân tích hệ thống** (*có thể không dùng khi mod offline, nhưng bắt buộc hiểu đúng bản chất phần cứng/OS*). Đọc sâu tại [`references/modern-ac-architecture-2026.md`](references/modern-ac-architecture-2026.md).
> **Liên kết tiếp theo**: Chốt Track modding offline -> chuyển sang [`/mod-dump`](../mod-dump/SKILL.md) -> [`/mod-create`](../mod-create/SKILL.md) -> [`/mod-test`](../mod-test/SKILL.md).

---

## 0. Kiến Trúc 5 Tầng Của Anti-Cheat Hiện Đại (2025–2026)

```text
Layer 5: Server-Side & Behavioral ML  -> Server-authoritative state, statistical & AI aim/movement telemetry (FACEIT AI, VAC Live, Vanguard)
Layer 4: User-Mode & Input Telemetry  -> .text/VMT/overlay DLL hashing, window/affinity audit, HID & input-injection checks
Layer 3: Kernel Ring 0 Telemetry      -> Boot-start/runtime drivers, ObRegisterCallbacks, NMI/APC stack-walks, VAD/unbacked memory audits
Layer 2: OS Virtualization & Integrity -> VBS + HVCI (Memory Integrity), Microsoft Vulnerable Driver Blocklist, KPP/PatchGuard
Layer 1: Hardware & Boot Root of Trust -> TPM 2.0, Secure Boot, IOMMU (Intel VT-d / AMD-Vi) DMA remapping, PCIe/RNIC bus audits
```

> **Chi tiết kỹ thuật từng tầng** (bao gồm IOMMU, PCIe DMA vs RDMA/RNIC, Hypervisor/Timing checks, Anti-Tamper): nạp on-demand [`references/modern-ac-architecture-2026.md`](references/modern-ac-architecture-2026.md).

---

## STEP 1 — AC & ANTI-TAMPER FINGERPRINTING (Input từ `/mod-plan`)

### Bảng Nhận Diện Nhanh (Static Triage — Không Chạy Game)

| Hệ thống | Dấu hiệu nhị phân / Service | Mức tầng | Scope hành động |
|---|---|---|---|
| **None / Indie Custom** | Không có service/driver AC | — | Modding offline đầy đủ (Track C/A/B) |
| **Offline Anti-Tamper** (Denuvo, VMProtect, Themida, IL2CPP enc) | Packer section names, entropy cao, obfuscated metadata | User-mode / Binary | Static/Dynamic RE sạch trong phạm vi offline/private lab |
| **VAC / Client-Side AC** | `steamclient.dll` / custom client module | Layer 4 + Layer 5 (VAC Live) | **Online Competitive** — Chỉ phân tích kiến trúc / không sinh tool can thiệp match online |
| **EasyAntiCheat (EAC / EOS)** | `EasyAntiCheat_EOS.exe`, `EasyAntiCheat_EOS.sys` | Layer 2–5 | **Online Kernel AC** — Chỉ phân tích kiến trúc phòng thủ |
| **BattlEye (BE)** | `BEService.exe`, `BEClient_x64.dll`, `BEDrv.sys` | Layer 2–5 | **Online Kernel AC** — Chỉ phân tích kiến trúc phòng thủ |
| **Vanguard / EA Javelin (EAAC) / Ricochet** | Boot-start driver (`vgk.sys`, `EAAntiCheat.GameService.exe`, ...) | Layer 1–5 (Boot + TPM/IOMMU) | **Online Boot-Level AC** — Chỉ phân tích kiến trúc phòng thủ |
| **FACEIT AC** | Kernel driver + bắt buộc IOMMU/TPM 2.0/Secure Boot | Layer 1–5 (ML + Hardware) | **Online Hardware-Enforced AC** — Chỉ phân tích kiến trúc phòng thủ |

---

## STEP 2 — DECISION GATE (Tách Bạch Offline Modding vs Online AC)

```text
Game mục tiêu là Multiplayer Online có Anti-Cheat bảo vệ trận đấu công khai?
├── YES -> STOP MOD IMPLEMENTATION. Chuyển sang chế độ Defensive / Educational Analysis:
│          Nạp references/modern-ac-architecture-2026.md để phân tích kiến trúc,
│          threat model hoặc kiểm chứng kỹ thuật (không viết tool né AC online).
└── NO (Single-player / Offline / Local Sandbox / Owned Target theo RoE.md) -> tiếp tục ↓

Mã nguồn / bytecode có thể khôi phục sạch không? (Godot .pck / Java JAR / Unity Mono DLL / Script)
├── YES -> TRACK C (Source / Bytecode Patch) — An toàn, sạch, bền vững nhất -> STOP
└── NO  -> tiếp tục ↓

Cần hiệu năng cao, gọi hàm engine trực tiếp hoặc UI tích hợp sâu (ImGui/Hook)?
├── YES -> TRACK B (Internal DLL / Mod Loader: BepInEx, UE4SS, MinHook/VMT)
└── NO  -> TRACK A (External Tool: minimal OpenProcess + Batch-Read RPM + Overlay riêng)
```

---

## STEP 3 — MODDING TRACKS CHO OFFLINE / SINGLE-PLAYER

| Track | Phương pháp | Ưu điểm | Guardrail bắt buộc |
|---|---|---|---|
| **Track C** *(Ưu tiên 1)* | **Source / Bytecode Patch** (GDRE Tools, Harmony/dnSpy, Javassist, asset unpack/repack) | 0 injection, 0 crash bộ nhớ, dễ bảo trì qua bản vá | Backup file gốc; kiểm tra checksum/manifest nếu game tự kiểm tra file |
| **Track A** *(Ưu tiên 2)* | **External Out-of-Process** (`OpenProcess` tối thiểu + `VirtualQueryEx` + Batch-Read struct) | Cô lập crash ngoài tiến trình game, dễ debug nhanh | Resolve-once tại init; đọc gộp struct (batch RPM); thread pacing không đốt CPU |
| **Track B** *(Ưu tiên 3)* | **Internal DLL** (`LoadLibrary`/proxy DLL như `version.dll`/`winmm.dll`, MinHook/VMT, BepInEx/UE4SS) | Truy cập con trỏ trực tiếp, gọi hàm engine gốc, 0 overhead IPC | Không lookup offset/symbol trong hot-path (`Update`/`Tick`/`Present`); dọn hook sạch khi unload |

---

## STEP 4 — TỔNG QUAN KỸ THUẬT PHÒNG THỦ AC HIỆN ĐẠI (Tóm Tắt Nhanh)

Bảng dưới đây thay thế thang đo `L1–L7` cũ (đã lỗi thời vì từng đánh dấu sai `Kernel/DMA = All resolved`):

| Bề mặt (Surface) | Cơ chế truyền thống hay bị hiểu lầm | Thực tế kiến trúc phòng thủ 2025–2026 |
|---|---|---|
| **User-mode Handle / Syscall** | Handle hijacking (`lsass`), Direct Syscall thô, đổi tên process kiểu `SystemInformer.exe` | `ObRegisterCallbacks` tước quyền handle; **Kernel Instrumentation Callbacks** + Call-Stack Walk bắt `RIP` ngoài `ntdll.dll`; tên công cụ debug phổ biến bị blocklist cứng. |
| **Overlay & Simulated Input** | `WDA_EXCLUDEFROMCAPTURE`, `SendInput`/`mouse_event`, Steam/OBS DLL code cave | Quét cửa sổ topmost + `GetWindowDisplayAffinity`; băm kiểm tra `.text` của `gameoverlayrenderer64.dll` / `graphics-hook64.dll`; kiểm tra cờ `LLMHF_INJECTED` & descriptor HID phần cứng. |
| **Kernel Driver & BYOVD** | Nạp driver ký lỗi thời (public BYOVD) hoặc unsigned mapper | **HVCI (Memory Integrity)** + **Microsoft Vulnerable Driver Blocklist** chặn cứng đa số driver dễ tổn thương; NMI/APC stack-walk phát hiện thực thi trong vùng nhớ không được ký (unbacked memory). |
| **PCIe DMA (FPGA 2-PC)** | “Không chạy code trên host nên bất tử vĩnh viễn” | **IOMMU (Intel VT-d / AMD-Vi)** chặn đọc physical RAM ngoài domain được cấp phép; kiểm tra 1:1 PCIe Config Space, BAR, capability, TLP timing và firmware signature. |
| **RDMA / RNIC (RoCEv2 / InfiniBand)** | “Bỏ hoàn toàn phần cứng, không cần FW, chạy qua dây mạng thường” | **Hiểu lầm phổ biến.** Vẫn bắt buộc cắm card PCIe Enterprise RNIC/HCA (ConnectX/E810); giao thức RDMA chuẩn đòi hỏi OS/Kernel máy chính đăng ký **Memory Region (`MR`/`rkey`)**; vẫn nằm dưới kiểm soát của IOMMU & cực kỳ lộ về device telemetry trên PC gaming. |
| **Server-Side Behavioral & ML** | “Đọc RAM không để lại dấu vết là an toàn” | Phân tích thống kê/ML phía server (phản xạ, đường chuột, pre-aim, góc nhìn, bất thường vật lý) độc lập hoàn toàn với phương thức đọc bộ nhớ. |

> Cần đối chiếu chi tiết cơ chế từng mục? Đọc [`references/modern-ac-architecture-2026.md`](references/modern-ac-architecture-2026.md).

---

## STEP 5 — ANTI-PASTA, ANTI-HYPE & EVIDENCE HYGIENE GATE

Khi đọc bài viết cộng đồng, mạng xã hội, GitHub hoặc forum RE:

1. **Anti-Hype Hardware Check (Chống tin đồn công nghệ):**
   - Trước khi tin bất kỳ tuyên bố nào kiểu *"không cần phần cứng"*, *"không cần firmware"*, *"bất tử trước mọi AC"*, bắt buộc kiểm chứng trên **3 câu hỏi gốc**:
     1. *Dữ liệu đi qua lớp vật lý/bus nào?* (PCIe, LAN/RNIC, USB HID?)
     2. *Ai nắm quyền dịch địa chỉ & cấp phép truy cập RAM?* (CPU MMU, IOMMU/VT-d, hay OS Memory Registration `MR`/`rkey`?)
     3. *Hành vi kết quả có vượt qua được Server-Side / ML Telemetry không?*
2. **Freshness Check:** Luôn kiểm tra ngày đăng và phản hồi mới nhất. Kiến thức/công cụ thời 2018–2022 (public BYOVD, raw direct syscall, `SystemInformer` camouflage, Steam overlay cave) mặc định là **lỗi thời** trừ khi có bằng chứng xác thực mới.
3. **Evidence Labeling (`Observed` vs `Inferred`):** Mọi offset, struct, cơ chế AC hay nhận định từ bài viết bên ngoài chỉ mang nhãn **`Inferred`** cho đến khi kiểm chứng trực tiếp trên nhị phân/môi trường thật (**`Observed`**).
4. **Nguyên tắc học kiến trúc:** Trích xuất *nguyên lý hệ thống* (OS internals, PCIe/IOMMU, engine ABI), không copy-paste mã nguồn trôi nổi không rõ nguồn gốc.

---

## QUICK REFERENCE — Chọn Track Cho Dự Án Modding / RE

| Loại game / Nhiệm vụ | Môi trường bảo vệ | Hướng xử lý chuẩn | Skill tiếp theo |
|---|---|---|---|
| **Godot / Unity Mono / Java (Offline)** | Không AC | **Track C** (Source/Bytecode Patch) | [`Java_Swing_Javassist_Modding`](../Java_Swing_Javassist_Modding/SKILL.md) / [`mod-create`](../mod-create/SKILL.md) |
| **Native C++ / Unity IL2CPP / UE (Offline)** | Không AC / nhẹ | **Track A** (External) hoặc **Track B** (Internal DLL) | [`Reverse_Engineering_Offsets`](../Reverse_Engineering_Offsets/SKILL.md) -> [`mod-create`](../mod-create/SKILL.md) |
| **Offline Game có Packer / Anti-Tamper** | Obfuscation / Metadata enc | Static triage trước -> Dynamic tracing có kiểm soát | [`static-binary-triage`](../static-binary-triage/SKILL.md) -> [`dynamic-runtime-tracing`](../dynamic-runtime-tracing/SKILL.md) |
| **Online Competitive Game (Vanguard/EAC/BE/FACEIT/VAC)** | Kernel + Hardware + ML AC | **Architecture & Defense Study Only** (không viết tool can thiệp online) | [`references/modern-ac-architecture-2026.md`](references/modern-ac-architecture-2026.md) |
