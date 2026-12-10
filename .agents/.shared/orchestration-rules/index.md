# Quy tắc Điều phối Đa Tác Tử (Unified 3-Tier & Native Swarm Rules)

> Tài liệu chuẩn hóa cơ chế phối hợp nhóm giữa Jarvis (Coordinator) và **Built-in Native Swarm** (`swarm`, `swarm_monitor`, `swarm_narrator`). **CẤM** dùng `invoke_subagent` (`self`/`research`) và `run_workflow` (chỉ ngoại lệ `browser` subagent `Model: "flash"` cho webview UI trực quan, và `egm-*` khi chạy `/egm-*` review Design Doc lớn).

## 1. Phễu Điều Phối 3 Tầng (`Swarm-Only`)
1. **Tầng 0 — Direct Scalpel (`<= 5` files, 1 phân hệ)**: Jarvis xử lý trực tiếp bằng các lệnh đọc/sửa song song. Không khởi tạo worker để tối ưu tốc độ và tiết kiệm Quota.
2. **Tầng 1 — Swarm Scouts & Goldfish Fresh-Eyes (`swarm` + `Hydrogen Low/Medium`)**: Dùng cho 2–3 nhánh tra cứu Read-Only độc lập (`workspace: "inherit"`) hoặc `/audit goldfish` (CẤM truyền `fork` để đảm bảo ngữ cảnh trắng hoàn toàn, chống tự khen; lỗi/timeout ghi `not run`).
3. **Tầng 2 — Native Swarm (`/orchestrate` + `swarm`)**: Dùng cho tác vụ `> 5` files, đa phân hệ, hoặc cần kiểm chéo `Author <-> @verifier`. Gọi `swarm{action:"models"}`, pin `Gemini 4 Hydrogen (Low)` cho `monitor`/`narrator`/readers và `Gemini 4 Hydrogen (Medium)` cho `author`/`verifier` (`High`/`Neon` chỉ khi User yêu cầu rõ hoặc kiến trúc lõi).

## 2. Kỷ Luật Vận Hành Native Swarm
- **Contract-First Brief**: Bài giao việc đầu tiên trên bảng tin phải khóa rõ phạm vi file sở hữu, vùng cấm chạm, hợp đồng giao tiếp (`Boundary Contract` / `evidence_id`), và tiêu chí hoàn thành.
- **Cô lập Workspace**: Dùng `workspace: "share"` cho các Author sửa code/build đồng thời; dùng `workspace: "inherit"` cho các worker chỉ đọc và `verifier`.
- **Giao tiếp qua `#seq` & `#channels`**: Chỉ tham chiếu chéo bằng mã bài `#seq` trên bảng tin (cấm copy-paste dài dòng); chia kênh riêng khi nhóm `> 6` workers; chỉ `@mention` đúng người cần hành động tiếp theo vì mỗi `@mention` sẽ đánh thức 1 lượt chạy.
- **Giám sát Tự động**: Thêm worker `monitor` (`swarm_monitor`) canh kẹt tự động mỗi 3 phút và `narrator` (`swarm_narrator`) duy trì Overview khi khả dụng.
