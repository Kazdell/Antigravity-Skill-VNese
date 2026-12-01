---
name: bb-recon
description: >-
  Khảo sát bề mặt tấn công trong phạm vi được ủy quyền: phân tích Scope chương trình,
  thu thập tài sản thụ động/chủ động, trích xuất endpoint/route từ JS, phát hiện tài nguyên
  lộ cấu hình và xếp hạng mục tiêu theo mức độ rủi ro nghiệp vụ.
---

# /bb-recon — Authorized Scope Mapping & Attack Surface Discovery

Thực hiện Pha 1–2 của quy trình kiểm thử: khóa biên phạm vi, lập bản đồ tài sản và ưu tiên bề mặt có giá trị nghiệp vụ cao.

## 1. Khóa Scope trước khi chạy công cụ

1. Đọc `.agents/state/RoE.md`; trích xuất 3 danh sách: `in-scope`, `out-of-scope`, `excluded-classes`.
2. Phân loại route khảo sát:
   - **Wide Recon**: Dùng cho phạm vi wildcard (`*.target.com`) hoặc chương trình mới mở rộng tài sản.
   - **Deep Mapping**: Dùng cho ứng dụng web/API chính đã xác định rõ domain.
3. Luôn loại trừ domain ngoài phạm vi và nhà cung cấp bên thứ ba (CDN, SaaS ngoài danh sách) trước khi gửi probe chủ động.

## 2. Đường ống khảo sát có thứ tự (Passive -> Active -> Deep Mapping)

1. **Bước 1 — Thu thập thụ động (Passive Asset Inventory)**:
   - Tổng hợp subdomain từ nguồn chứng chỉ công khai (Certificate Transparency), DNS thụ động (`subfinder`, `amass -passive`), kho lưu trữ URL cũ (`gau`, `waybackurls`).
   - Kiểm tra phạm vi chương trình công khai (nếu chương trình hỗ trợ API phạm vi chính thức).
2. **Bước 2 — Xác minh host sống & Nhận diện công nghệ (Live Probing)**:
   - Phân giải DNS (`dnsx`) và thăm dò HTTP có kiểm soát tốc độ theo `Rate Limit` trong `RoE.md` (`httpx -status-code -title -tech-detect`).
   - Ghi nhận dấu hiệu stack: framework (Spring Boot, Next.js, Laravel, Express, ASP.NET), kiểu xác thực (Cookie, JWT, OAuth/OIDC, SAML), loại API (REST, GraphQL, gRPC, WebSocket).
3. **Bước 3 — Khám phá bề mặt ứng dụng & JavaScript (Deep Surface Mapping)**:
   - Thu thập tệp JS frontend, bản đồ route/API, đặc tả OpenAPI/Swagger hoặc GraphQL schema (nếu công khai).
   - Quét bí mật cấu hình vô tình lộ trong bundle hoặc repo công khai bằng công cụ có xác minh (`trufflehog --only-verified`, `gitleaks`) — không báo cáo khóa thử nghiệm hoặc khóa không có quyền truy cập.
   - Nếu mục tiêu là ứng dụng Electron/Desktop/APK trong phạm vi: kết hợp `reverse-engineer-anything` (`analyze_javascript_application` / `inspect_android_package` / `inspect_web_network_capture`) để trích xuất bảng API (`api-surface`).
4. **Bước 4 — Xếp hạng mục tiêu (Surface Prioritization)**:
   - Ưu tiên cao nhất: Luồng xác thực/SSO, quản trị đa tổ chức (multi-tenant), thanh toán/ví/khuyến mãi, tải lên/xử lý tệp, tính năng nhập từ URL/webhook, API phiên bản cũ (`v1` song song `v2`), và tính năng mới phát hành.
   - Ghi snapshot manifest bề mặt để dễ so sánh thay đổi (regression diff) ở các đợt kiểm thử sau.

## 3. Danh mục kiểm tra nhanh bề mặt cấu hình (Quick Surface Checks)

- Tài liệu/endpoint chẩn đoán vô tình mở công khai (Swagger, Actuator, GraphQL introspection) — chỉ ghi nhận làm dữ liệu đầu vào để tìm lỗi tác động thật, **không** nộp đơn lẻ.
- Bất nhất đặt tên tham số hoặc định dạng lỗi giữa các endpoint (dấu hiệu nhiều dịch vụ/nhóm phát triển khác nhau có mức kiểm soát phân quyền không đồng đều).
- Phân biệt rõ dữ liệu đã công khai trên giao diện ẩn danh với dữ liệu cần bảo vệ để tránh báo cáo nhầm.
