---
name: mod-test
description: >-
  Kiểm thử cô lập theo từng giai đoạn (Phased Isolation Testing: Silent Read ->
  Overlay -> Memory Write -> Hook/DLL -> Behavioral Baseline) trên tài khoản phụ
  hoặc VM để phát hiện sớm vector Anti-Cheat.
---

# /mod-test — Performance, Stability & Anti-Cheat Isolation Testing

> **Skill Navigation**: [`/mod-master`](../mod-master/SKILL.md) | [`/mod-plan`](../mod-plan/SKILL.md) ➔ [`/mod-dump`](../mod-dump/SKILL.md) ➔ [`/mod-create`](../mod-create/SKILL.md) ➔ `/mod-test` ➔ [`/mod-debug`](../mod-debug/SKILL.md) ➔ [`/handover`](../handover/SKILL.md)

## CRITICAL RULES
1. **Compile & Static Layout First**: Trước khi gắn vào game, đảm bảo build sạch (`0` lỗi, toàn bộ `static_assert(offsetof(...))` PASS).
2. **NO MAIN ACCOUNTS (Nếu có AC)**: Chỉ kiểm thử trên tài khoản phụ (burner/alt) hoặc VM cô lập với Kernel AC (`EAC`, `BattlEye`, `Vanguard`, `nProtect`).
3. **Branch by Game Type**: Chọn đúng **Nhánh 1 (Single-Player / Offline)** hoặc **Nhánh 2 (Multiplayer / AC)** bên dưới.

---

## Nhánh 1 — Single-Player / Offline (Functional + Stability + Performance Profiling)

1. **Functional & Toggle Check**: Bật/tắt từng tính năng mod, kiểm tra giá trị thay đổi đúng như kỳ vọng và **hoàn tác sạch (restore)** khi tắt hoặc nhấn phím eject.
2. **Performance Profiling Gate (Bắt buộc)**:
   - Đo **FPS & Frame-time (1% low)** trước và sau khi bật mod (bao gồm khi mở/đóng menu). Mục tiêu: sụt FPS `~0%` (overhead `< 0.5ms/frame`, CPU mod thread `< 1-2%`).
   - Nếu tụt FPS hoặc khựng (micro-stutter) → lập tức chuyển sang [`/mod-debug §2.5`](../mod-debug/SKILL.md) kiểm tra hot paths / polling loop.
3. **Stability & Stale-Pointer Stress Test**:
   - Thử **chuyển màn / đổi map / load save / Alt+Tab / đổi độ phân giải** trong 5–10 phút để chắc chắn không bị stale pointer (`0xC0000005`), không crash `ResizeBuffers`, không rò rỉ handle/RAM.

---

## Nhánh 2 — Multiplayer / Có Anti-Cheat (Phased Isolation Testing)

Chạy lần lượt từ Phase 1 → Phase 4, dừng ngay tại phase đầu tiên bị cảnh báo để khoanh vùng chính xác vector phát hiện:
1. **Phase 1 — Silent Read**: Chỉ đọc bộ nhớ (hoặc load DLL/Driver tắt mọi tính năng) trong 10 phút → kiểm tra có bị flag handle/module không.
2. **Phase 2 — Read + Overlay**: Bật vẽ khung hình, chưa ghi bộ nhớ → kiểm tra phát hiện cửa sổ/hook đồ họa.
3. **Phase 3A — Memory Write**: Kích hoạt ghi giá trị bộ nhớ thuần túy (chưa cài inline hook) → kiểm tra memory integrity scan.
4. **Phase 3B/3C — Function Hook & Full DLL**: Kích hoạt detour/VMT hook và toàn bộ tính năng → kiểm tra code/memory integrity scan.

### Behavioral Baseline Check (Server-Side AC / FairFight)
- Đối chiếu khi bật mod so với baseline người chơi thật: tỉ lệ thắng/KDA trong `±2 sigma`, phản xạ tự nhiên (`> 100ms`), không vượt trần vật lý game. Nếu vượt ngưỡng → áp dụng [`AC_Bypass_Strategy §5`](../AC_Bypass_Strategy/SKILL.md).

---

## 3. Ghi Nhận Kết Quả & Điều Hướng Tiếp Theo
- **Tất cả PASS**: Cập nhật `docs/PLAN-{GameName}.md` (đánh dấu 100% Obligation Checklist) và gọi `/handover` khi kết thúc phiên.
- **Crash, lệch offset hoặc tụt FPS**: Chuyển sang [`/mod-debug`](../mod-debug/SKILL.md).
- **Bị AC flag ở Phase 1–3**: Tăng Stealth Level theo [`AC_Bypass_Strategy`](../AC_Bypass_Strategy/SKILL.md) rồi cập nhật lại qua [`/mod-create`](../mod-create/SKILL.md).
