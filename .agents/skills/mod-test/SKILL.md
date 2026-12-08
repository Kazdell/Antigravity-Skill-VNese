---
name: mod-test
description: "Verify mod offline: build/static_assert, toggle/restore, FPS <0.5ms & stress test. T: test mod, đo FPS."
---

# /mod-test — Performance, Stability & Restore Verification

> **Skill Navigation**: [`/mod-master`](../mod-master/SKILL.md) | [`/mod-plan`](../mod-plan/SKILL.md) ➔ [`/mod-dump`](../mod-dump/SKILL.md) ➔ [`/mod-create`](../mod-create/SKILL.md) ➔ `/mod-test` ➔ [`/mod-debug`](../mod-debug/SKILL.md) ➔ [`/handover`](../handover/SKILL.md)

## CRITICAL RULES
1. **Compile & Static Layout First**: Trước khi gắn vào game, đảm bảo build sạch (`0` lỗi, toàn bộ `static_assert(offsetof(...))` PASS).
2. **Backup-First cho Patch & Save Editor**: Xác nhận file backup gốc (`.bak` / `dump/original_*`) tồn tại và có thể khôi phục trước khi thử nghiệm ghi đè.
3. **Offline Scope Only**: Chỉ kiểm thử trực tiếp trên game Single-player / Offline / Local Sandbox theo `RoE.md`.

---

## 1. Functional, Restore & Performance Gate (Offline Modding)

1. **Functional & Toggle Check**: Bật/tắt từng tính năng mod, kiểm tra giá trị thay đổi đúng như kỳ vọng và **hoàn tác sạch (restore)** khi tắt hoặc nhấn phím eject (`END`).
2. **Performance Profiling Gate (Bắt buộc)**:
   - Đo **FPS & Frame-time (1% low)** trước và sau khi bật mod (bao gồm khi mở/đóng menu). Mục tiêu: sụt FPS `~0%` (overhead `< 0.5ms/frame`, CPU mod thread `< 1-2%`).
   - Nếu tụt FPS hoặc khựng (micro-stutter) → lập tức chuyển sang [`/mod-debug §2.5`](../mod-debug/SKILL.md) kiểm tra hot paths / polling loop.
3. **Stability & Stale-Pointer Stress Test**:
   - Thử **chuyển màn / đổi map / load save / Alt+Tab / đổi độ phân giải** trong 5–10 phút để chắc chắn không bị stale pointer (`0xC0000005`), không crash `ResizeBuffers`, không rò rỉ handle/RAM.
4. **Save Editor Round-Trip Check** *(nếu là Save Editor)*:
   - Export JSON → không sửa gì → Re-encode → so sánh load lại vào game không báo lỗi corrupt save trước khi sửa giá trị thật.

---

## 2. Ghi Nhận Kết Quả & Điều Hướng Tiếp Theo
- **Tất cả PASS**: Cập nhật `docs/PLAN-{GameName}.md` (đánh dấu 100% Obligation Checklist) và gọi `/handover` khi kết thúc phiên.
- **Crash, lệch offset hoặc tụt FPS**: Chuyển sang [`/mod-debug`](../mod-debug/SKILL.md).
