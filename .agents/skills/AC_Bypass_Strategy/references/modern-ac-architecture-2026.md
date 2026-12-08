# Modern Online Anti-Cheat Architecture Reference (2025–2026)

> **Mục đích tài liệu**: Tham chiếu kỹ thuật chuyên sâu (Defensive / Educational / Systems Architecture) về cơ chế bảo vệ của các hệ thống Anti-Cheat hiện đại (Riot Vanguard, FACEIT AC, EasyAntiCheat EOS, BattlEye, EA Javelin/EAAC, Ricochet, VAC Live).
> **Cách dùng**: Chỉ nạp on-demand khi cần đánh giá kiến trúc bảo vệ, kiểm chứng tin đồn/hype kỹ thuật (ví dụ DMA vs RDMA), hoặc hiểu tác động của cơ chế OS/Hardware tới Reverse Engineering.

---

## 1. Platform & Boot-Time Root of Trust (Layer 1–2)

Các AC cạnh tranh hiện đại không còn chờ game chạy mới khởi động; chúng neo độ tin cậy xuống thẳng nền tảng phần cứng và chuỗi khởi động hệ điều hành:

- **Boot-Start Kernel Drivers:** Driver nạp sớm ngay từ giai đoạn boot (ví dụ `vgk.sys` của Vanguard) để quan sát toàn bộ driver/module nạp sau đó, chặn các kỹ thuật load-then-unload trước khi game mở.
- **TPM 2.0 + Secure Boot Attestation:** Xác thực tính toàn vẹn chuỗi khởi động UEFI/bootloader và danh tính phần cứng (HWID attestation khó giả mạo hơn ở mức firmware).
- **VBS (Virtualization-Based Security) & HVCI (Memory Integrity):** Windows chạy kernel trong môi trường cách ly bởi hypervisor (VTL0 vs VTL1). Mọi trang code trong Ring 0 bắt buộc trải qua kiểm tra chữ ký nghiêm ngặt (không cho cấp phát/thực thi trang RWX tùy tiện trong kernel).
- **Microsoft Vulnerable Driver Blocklist:** Danh sách chặn cấp hệ điều hành (kết hợp blocklist riêng của từng AC) vô hiệu hóa hàng loạt driver ký số cũ có lỗ hổng đọc/ghi RAM vật lý (**kết thúc kỷ nguyên public BYOVD** kiểu các driver GIGABYTE/Razer/Intel đời cũ).

---

## 2. Kernel & Hypervisor Telemetry (Layer 3)

Khi hoạt động ở Ring 0, AC không chỉ quét signature tĩnh mà tập trung vào **bất thường thực thi (execution anomalies)**:

| Cơ chế | Bản chất kỹ thuật | Tác động thực tế |
|---|---|---|
| **`ObRegisterCallbacks`** | Hook hợp pháp của Windows Kernel lên quá trình mở/nhân bản handle (`PROCESS_VM_READ`/`WRITE`). | Tự động hạ quyền (strip) các handle từ tiến trình lạ, vô hiệu hóa phần lớn kỹ thuật external RPM/WPM và handle hijacking cơ bản. |
| **NMI & APC Call-Stack Walking** | Gửi Non-Maskable Interrupt / APC để chụp call stack của mọi luồng (thread) đang chạy (cả user-mode lẫn kernel-mode). | Phát hiện ngay các thread đang thực thi ở vùng địa chỉ không thuộc bất kỳ module ký số hợp lệ nào (**unbacked executable memory**). |
| **VAD & Memory Backing Audit** | Kiểm tra Virtual Address Descriptor, trang `PAGE_EXECUTE_READWRITE` (`RWX`), và sự khớp nhau giữa file trên đĩa với trang nhớ ánh xạ. | Khiến việc ẩn module khỏi `PEB.Ldr` không còn đủ tác dụng che giấu. |
| **Kernel Instrumentation Callbacks** | Đăng ký callback kiểm tra địa chỉ trả về (`RIP`) mỗi khi syscall chuyển từ Ring 0 về Ring 3. | Vô hiệu hóa **Direct Syscall thô** (nhảy `syscall` từ `.text` riêng); buộc mọi phân tích syscall hiện đại phải tính đến tính hợp lệ của toàn bộ call stack. |
| **Hypervisor & Timing Checks** | Đo độ trễ lệnh nhạy cảm (`CPUID`, `RDTSC`, MSR access) và kiểm tra dấu vết VM/EPT. | Phát hiện môi trường ảo hóa không chuẩn hoặc các hypervisor tự chế can thiệp vào luồng thực thi. |

---

## 3. Hardware Bus-Master & Interconnect Defense: DMA vs RDMA Reality

Đây là vùng nhiều tin đồn/thổi phồng nhất giai đoạn 2025–2026. Hiểu đúng kiến trúc bus PCIe và quản trị bộ nhớ phần cứng là bắt buộc.

### 3.1. IOMMU (Intel VT-d / AMD-Vi) — Tường Lửa Bộ Nhớ Phần Cứng
- Trong kiến trúc PC cũ không bật IOMMU, bất kỳ thiết bị PCIe nào có quyền *Bus Master* đều có thể phát gói **TLP (Transaction Layer Packet)** đọc/ghi thẳng physical RAM mà không qua CPU/OS.
- Khi **IOMMU (VT-d / AMD-Vi)** được bật và cưỡng chế (như yêu cầu bắt buộc trên FACEIT AC, Windows Kernel DMA Protection và các cấu hình Vanguard mới):
  - Mọi giao dịch DMA từ thiết bị PCIe đều phải đi qua **bảng dịch địa chỉ thiết bị (IOMMU page tables)** tương tự MMU của CPU.
  - Mỗi thiết bị bị nhốt trong một **domain bộ nhớ riêng**, chỉ được phép truy cập các trang vật lý mà OS kernel đã ánh xạ hợp lệ cho driver của chính thiết bị đó.
  - Mọi yêu cầu đọc/ghi ra ngoài domain (như vùng nhớ của process game hoặc kernel) sẽ bị **phần cứng IOMMU chặn đứng và sinh lỗi (DMA fault)**.

### 3.2. PCIe FPGA DMA — Vì Sao Không Còn Là “Vùng An Toàn Tuyệt Đối”
- **Cơ chế gốc:** Cắm board FPGA vào khe PCIe/M.2 máy chính, kết nối USB sang máy phụ để đọc RAM qua TLP.
- **Bề mặt kiểm tra của AC hiện đại:**
  1. **PCIe Configuration Space & Capability Audit:** So khớp 1:1 Vendor/Device ID, BAR sizes, MSI/MSI-X, DSN, PCIe extended capabilities với thiết bị thật.
  2. **Firmware & Behavioral Heuristics:** Phát hiện firmware công khai/nhân bản hàng loạt, bất thường tốc độ phản hồi config-space hoặc thiết bị "ma" không hoạt động đúng chức năng thực (ví dụ giả danh card Wi-Fi nhưng không có lưu lượng/driver khớp thực tế).
  3. **IOMMU Enforcement:** Khóa quyền đọc physical RAM tùy tiện ở cấp phần cứng.

### 3.3. Giải Phẫu Thực Tế RDMA / RNIC (RoCEv2 / InfiniBand) — Fact vs Myth

**Bản chất RDMA (Remote Direct Memory Access):** Công nghệ mạng hiệu năng cao cho phép hai máy trao đổi dữ liệu trực tiếp từ bộ nhớ sang bộ nhớ thông qua card mạng chuyên dụng (**RDMA HCA / RNIC** như NVIDIA/Mellanox ConnectX, Intel E810) nhằm bỏ qua overhead copy của CPU/TCP stack trong Data Center & AI Cluster.

| Tiêu chí | Tin đồn trên mạng (“RDMA ProMax 2026”) | Sự thật kiến trúc phần cứng & OS |
|---|---|---|
| **Phần cứng trên máy chính** | “Bỏ hoàn toàn card cắm thêm, chạy qua mạng bình thường” | **SAI.** Card LAN onboard phổ thông (Realtek, Intel I225/I226) **không hỗ trợ phần cứng RDMA**. Vẫn bắt buộc cắm **card PCIe Enterprise RNIC/HCA** (ConnectX-4/5/6/7, E810...) + cáp SFP+/QSFP. Nếu dùng **Soft-RoCE (`rxe`)** thì chạy hoàn toàn bằng phần mềm trong OS kernel — mất sạch lợi thế phần cứng. |
| **Cần Firmware / Code trên máy chính?** | “Không cần FW, không chạy gì trên máy chính” | **SAI CỐT LÕI.** Đúng là không cần *custom spoofed FPGA firmware* (vì RNIC là thiết bị thật với driver WHQL thật). **Tuy nhiên**, theo chuẩn RDMA, máy ngoài **không thể tự đọc RAM tùy ý**: OS/Kernel máy chính bắt buộc phải khởi tạo **Queue Pair (QP)**, thực hiện **Memory Registration (`MR`)**, ghim trang vật lý (pin pages) và cấp **`rkey` (Remote Key)** cho vùng nhớ được phép đọc. Muốn đăng ký vùng nhớ của game (hoặc thao túng bảng MPT/MTT của card), **vẫn bắt buộc phải có code Ring 0 / exploit trên chính máy chủ** → quay về đầy đủ các rào cản Kernel (HVCI, Blocklist, integrity). |
| **Khả năng bị AC phát hiện** | “Máy chính sạch hoàn toàn, AC không thể phát hiện” | **SAI.** (1) **IOMMU** áp dụng cho *mọi* thiết bị PCIe bus-master, bao gồm cả RNIC. (2) Tỉ lệ game thủ gia đình cắm card mạng Data Center (ConnectX/InfiniBand) và mở RDMA Queue Pair/MR gần bằng 0 → **tín hiệu telemetry cực kỳ bất thường** để AC audit sâu. (3) Không vượt qua được lớp **Server-Side Behavioral/ML**. |

---

## 4. User-Mode Integrity, Input Attestation & Server-Side ML (Layer 4–5)

- **Code & Hook Integrity:** Kiểm tra băm (`.text`, IAT, VMT) của tiến trình game **lẫn các DLL thứ ba từng được xem là "an toàn"** như `gameoverlayrenderer64.dll` (Steam) và `graphics-hook64.dll` (OBS).
- **Window & Overlay Audit:** Phát hiện cửa sổ transparent topmost phủ lên game, kiểm tra cờ `WDA_EXCLUDEFROMCAPTURE` qua `GetWindowDisplayAffinity` như một tín hiệu heuristic mạnh.
- **Input & HID Attestation:**
  - Phần mềm: Hook mức thấp (`WH_MOUSE_LL`) kiểm tra cờ `LLMHF_INJECTED` từ `SendInput`/`mouse_event`.
  - Phần cứng: Đối chiếu USB HID descriptor, tốc độ polling bất thường, hoặc hai nguồn chuột song song (các bộ mô phỏng HID rời kiểu Arduino/KMBox) kết hợp với phân tích quỹ đạo di chuột.
- **Server-Authoritative & Behavioral ML (Lớp phòng thủ cuối cùng):**
  - Ngay cả khi kẻ tấn công có thể đọc RAM hoàn toàn vô hình (bằng bất kỳ cơ chế phần cứng nào), dữ liệu gameplay vẫn phải gửi lên server.
  - Các hệ thống AI/ML phía server (FACEIT AI, VAC Live, Riot telemetry) phân tích phân phối thời gian phản xạ, vi chuyển động tâm ngắm, tương quan pre-aim qua tường (occlusion/fog-of-war server-side culling) và độ lệch thống kê dài hạn để gắn cờ hoặc khóa trễ (delayed ban wave).

---

## 5. Anti-Tamper & Binary Hardening (Bối Cảnh RE & Offline Modding)

Kiến thức tầng bảo vệ nhị phân rất hữu ích kể cả khi phân tích game **Single-player / Offline**:

| Kỹ thuật | Công cụ phổ biến | Ảnh hưởng tới quy trình RE |
|---|---|---|
| **Code Virtualization / Packing** | VMProtect, Themida, Denuvo Anti-Tamper | Biến mã máy gốc thành bytecode chạy trên VM nội bộ; phân tích tĩnh bằng decompiler thông thường giảm hiệu quả, đòi hỏi triage entropy/section trước và khoanh vùng hàm không bị ảo hóa. |
| **Engine Asset & Metadata Encryption** | Unity IL2CPP `global-metadata.dat` encryption, Unreal `.pak` AES encryption | Dumper mặc định thất bại; cần nhận diện đúng phiên bản engine và điểm giải mã trong chuỗi nạp (xem thêm `Reverse_Engineering_Offsets` & `static-binary-triage`). |
| **Integrity & Anti-Debug Checks** | CRC/hash check trên `.text`, `IsDebuggerPresent`, `NtQueryInformationProcess`, timing checks | Gây crash hoặc thoát game khi attach debugger thông thường; luôn áp dụng nguyên tắc **Static-First** trước khi chuyển sang Dynamic Tracing. |

---

## 6. Anti-Hype Checklist (Kiểm Chứng Nhanh Tuyên Bố Kỹ Thuật)

Dùng khung 4 câu hỏi này mỗi khi gặp tin đồn công nghệ mới về AC / hardware security:

1. **Physical Path:** Tuyên bố có bỏ qua yêu cầu phần cứng bắt buộc của chuẩn giao thức không? *(Ví dụ: RDMA cần RNIC/HCA thật, không chạy phần cứng trên card LAN phổ thông).*
2. **Memory Authorization:** Ai cấp quyền truy cập vật lý/ảo tới vùng nhớ mục tiêu — CPU MMU, **IOMMU**, hay **Memory Registration (`MR`/`rkey`)** do OS cấp?
3. **Host Trust Assumption:** Giải pháp có âm thầm đòi hỏi quyền **Ring 0 / exploit** trên máy chính không? Nếu có, nó chịu toàn bộ ràng buộc HVCI + Blocklist + Stack-walk.
4. **Behavioral Independence:** Dù ẩn được ở tầng bộ nhớ, đầu ra hành vi có tồn tại được trước **Server-Side Validation & ML Telemetry** không?
