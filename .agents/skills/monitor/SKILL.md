---
name: monitor
description: >-
  Thiết lập và kiểm tra hệ thống Observability cho ứng dụng (Structured JSON
  Logging, Error Tracking như Sentry/Datadog, Health Check endpoint và Alerting).
---

# /monitor — DevOps Observability & Health Monitoring

Thiết lập hoặc rà soát năng lực giám sát vận hành cho ứng dụng. *(Lưu ý: Để giám sát chống kẹt cho đội hình Swarm, hệ thống dùng skill riêng `swarm_monitor`).*

## Các Bước Triển Khai

1. **Structured Logging**:
   - Cấu hình log định dạng JSON chuẩn (kèm `timestamp`, `level`, `requestId`/`traceId`, và che các trường nhạy cảm PII/tokens).
2. **Error Tracking**:
   - Tích hợp SDK giám sát lỗi phù hợp với tech stack (Sentry, OpenTelemetry, Datadog, v.v.).
3. **Health & Readiness Endpoints**:
   - Xây dựng `/health` (liveness) và `/ready` (kiểm tra kết nối DB/Cache cốt lõi với timeout ngắn).
4. **Thresholds & Alerting**:
   - Định nghĩa ngưỡng cảnh báo cho tỉ lệ lỗi 5xx, độ trễ p95/p99 và mức tiêu thụ tài nguyên.
