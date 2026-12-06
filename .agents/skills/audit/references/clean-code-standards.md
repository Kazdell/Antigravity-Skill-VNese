# Clean Code, Deep Modules & Refactoring Standards

Tài liệu tham chiếu on-demand cho `/audit fix` (hoặc `/audit clean`) — **chế độ duy nhất được phép sửa file**.

---

## 1. Comment Hygiene (Lọc Rác Comment AI)

- **XÓA các mẫu comment rác thường gặp do AI sinh ra**:
  - Banner trang trí vô nghĩa (`// ============== HELPERS ==============`, `// --- Section ---`).
  - Comment kể lại hiển nhiên những gì dòng code ngay dưới đã nói (*narrator comments*: `// increment counter`, `// return result`).
  - Comment đánh số bước vụn vặt (`// Step 1: validate`, `// Step 2: save`) trong hàm ngắn rõ nghĩa.
  - Diễn giải dài 3–4 dòng cho một sự thật 1 dòng, hoặc chèn emoji trong comment mã nguồn.
- **GIỮ TUYỆT ĐỐI**:
  - Comment giải thích **WHY** (quy tắc nghiệp vụ, ràng buộc dữ liệu, lý do đánh đổi thiết kế).
  - Comment về **workaround / bug thư viện / concurrency / invariant** (`SAFETY:`, lock ordering, ticket `TODO(owner): ... — TICKET`).
- **Kỷ luật an toàn**: Khi tác vụ chỉ yêu cầu dọn comment, **cấm sửa bất kỳ dòng logic code nào**.

---

## 2. Ousterhout Deep Modules & AI-Navigable Code

Ưu tiên **Deep Module** (giao diện ngoài tối giản, che giấu tốt độ phức tạp bên trong) và mã nguồn dễ tra cứu bằng `ripgrep`/AST:

| Anti-Pattern | Mức độ | Dấu hiệu & Cách refactor |
| --- | --- | --- |
| `shallow-module-fragmentation` | High | Xé nhỏ 5–10 file/wrapper mỏng chỉ bọc 3–5 dòng logic -> gộp thành 1 module sâu có trách nhiệm gắn kết. |
| `pass-through-method-chain` | Medium | Hàm/Service chỉ chuyển tiếp nguyên vẹn tham số xuống lớp dưới mà không biến đổi khái niệm domain -> bỏ lớp trung gian thừa. |
| `temporal-decomposition-leak` | Medium | Tách module thuần theo thứ tự chạy (`readStep`, `parseStep`, `writeStep`) khiến nhiều file cùng phải biết chung 1 định dạng nội bộ -> gom kiến thức định dạng về 1 chủ sở hữu. |
| `boolean-prop-proliferation` | Medium | Hàm hoặc UI component nhận $\ge 2$ cờ boolean (`isCompact`, `isPrimary`, `withRetry`) đẻ ra $2^N$ nhánh ẩn -> thay bằng enum variant hoặc composition. |
| `non-grepable-barrel-maze` | Medium | Chuỗi re-export `index.ts` nhiều tầng hoặc ghép chuỗi động tên event/symbol làm gãy điều hướng `ripgrep`/AST -> import trực tiếp nguồn định nghĩa và dùng hằng số tường minh. |
| `error-without-remediation-hint` | Medium | Lỗi ném ra hoặc structured log chỉ báo thất bại chung chung -> kèm ngữ cảnh định danh và gợi ý hướng xử lý cụ thể. |

---

## 3. Ponytail 5-Step Ladder (Chống Over-Engineering)

Trước khi viết mới hoặc tách abstraction, đi tuần tự qua 5 nấc:
1. **YAGNI**: Đoạn code hoặc tính năng này có thực sự cần tồn tại không?
2. **Standard Library First**: Thư viện chuẩn của ngôn ngữ có giải quyết sẵn mà không cần viết thêm/cài thêm gói không?
3. **Native Platform Primitives**: Nền tảng / OS / Framework đã cung cấp sẵn cơ chế gốc chưa?
4. **Existing Dependencies & Shared Utils**: Dự án đã có helper/utility/thư viện tương đương chưa?
5. **1–5 Dòng Thay Vì 50 Dòng**: Có thể viết phẳng, rõ ràng trong vài dòng thay vì dựng thêm wrapper/factory/config dư thừa không?

---

## 4. Đặt Tên, Luồng Phẳng & 5 Anti-Patterns Cấm Tuyệt Đối (Zero Defensive Redundancy)

- **Đặt tên & Luồng phẳng**: Boolean `is/has/can/should*`, hàm động từ + danh từ, constant `UPPER_SNAKE_CASE`. Thay nested `if-else`/nested ternary bằng Guard Clauses, early return, lookup map hoặc combinators chuẩn. Không khởi tạo đối tượng nặng (regex, formatter, HTTP client) trong vòng lặp.
- **5 Anti-Patterns cấm tuyệt đối**:
  1. **CẤM Inline FQCN / Deep Module Paths**: Khai báo `import` / `use` / `using` tường minh ở đầu file.
  2. **CẤM check dư thừa sau Boundary Validation**: Dữ liệu đã parse/validate ở biên API thành kiểu an toàn thì không lặp lại kiểm tra `null`/rỗng ở tầng Service/Domain.
  3. **CẤM Speculative Abstractions**: Không thêm interface/trait/wrapper hay tham số "dự phòng tương lai" cho logic chỉ dùng 1 nơi.
  4. **CẤM nuốt lỗi hoặc `unwrap()`/`panic!` bừa bãi**: Mọi lỗi nghiệp vụ phải trả qua hệ thống lỗi miền chuẩn.
  5. **CẤM bẻ cong Production Code vì Test sai**: Test mock sai hợp đồng thì sửa test, không nhét nhánh phòng thủ rác vào production code.
- **Duplicate Consolidation**: Khi bắt gặp code clone (cùng thân hàm, khác tên/format), giữ 1 bản chuẩn và đổi caller với diff nhỏ nhất; bảo toàn số lượng test (`tests_after >= tests_before`). Tỉa toàn repo -> dùng `/shrink`.

---

## 5. Harness Testability & Delivery Seams (Chọn Lọc)

- **`in-process-over-mocking`**: Unit test chỉ mock ranh giới I/O ngoài (DB, HTTP, Queue, Clock); không mock các collaborator nội bộ dễ gãy khi refactor.
- **`test-logic-in-production`**: Cấm rẽ nhánh `if NODE_ENV === 'test'` / `if os.getenv("TEST")` trong production code.
- **`no-correlation-id`**: Handler/consumer phải truyền tiếp mã truy vết (`X-Request-Id` / `traceparent`) trong chuỗi gọi và log.
- **`missing-graceful-degradation`**: Mọi lời gọi dịch vụ ngoài (HTTP/Queue/Cache) phải có timeout rõ ràng, giới hạn retry và cơ chế fallback an toàn.

---

## 6. Hai Quy Luật Thép Khi Thực Thi & Nhận Review

1. **Verification Before Completion**: Cấm tuyên bố "Đã xong", "Đã sửa sạch", hoặc "Test pass" nếu chưa chạy lệnh biên dịch/lint/test phù hợp trong chính lượt hiện tại và dẫn đúng mã thoát + kết quả.
2. **No Performative Review Agreement**: Khi nhận góp ý review, **kiểm chứng thực tế trong mã nguồn và đối chiếu YAGNI** trước khi đồng ý hay sửa theo — không gật đầu máy móc.
