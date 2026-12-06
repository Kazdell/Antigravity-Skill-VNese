---
name: deploy
description: "[check | preview | production | rollback] Pre-flight, cân build (chặn .map), deploy & rollback an toàn."
---

# /deploy — Production & Preview Deployment

Điều phối kiểm tra trước triển khai (Pre-flight), đóng gói build, đẩy lên hạ tầng đích và xác minh sức khỏe dịch vụ.

## Các Chế Độ Hỗ Trợ
- `/deploy check` — Chỉ chạy Pre-deployment Checklist, chưa đẩy lên server.
- `/deploy preview` — Triển khai bản thử nghiệm / staging.
- `/deploy production` — Triển khai bản chính thức (yêu cầu User xác nhận cổng an toàn HITL).
- `/deploy rollback` — Khôi phục nhanh về phiên bản ổn định liền trước.

## Quy Trình 4 Bước

### 1. Pre-Deployment Checklist
- **Code & Build**: Typecheck / Lint / Build cục bộ sạch lỗi (`0 errors`).
- **Build Weight & Source-Map Gate**: Kiểm tra thư mục output (`dist/`, `build/`, `.next/`, `target/release/`, `bin/Release/`): chặn `.map` source maps lọt lên production (lộ source & phình gói), rà top file nặng bất thường và asset đóng gói trùng (dùng `/shrink weigh` khi cần).
- **Security**: Không lộ biến nhạy cảm cứng trong repo; file `.env.example` và cấu hình biến môi trường đã khớp.
- **Approval Gate**: Xác nhận rõ môi trường đích với User trước khi chạy lệnh deploy thật.

### 2. Build & Triển Khai Theo Nền Tảng
- **Vercel**: `vercel` (preview) / `vercel --prod` (production)
- **Railway**: `railway up`
- **Fly.io**: `fly deploy`
- **Docker / Self-hosted**: `docker compose build && docker compose up -d`

### 3. Post-Deploy Health Check
- Kiểm tra HTTP status endpoint `/health`, kết nối CSDL và log khởi động 30 giây đầu.

### 4. Báo Cáo Triển Khai / Phương Án Rollback
- Xuất tóm tắt phiên bản, môi trường, URL và trạng thái Health Check (kèm lệnh rollback tức thì nếu phát sinh lỗi).
