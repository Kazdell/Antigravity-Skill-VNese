# Shrink Heuristics — Triage `Keep / Risky / Safe`, Clones & Build Weight

Tài liệu tham chiếu on-demand cho `/shrink` (tinh lọc từ `shrink-anything`).

---

## 1. Nguyên Tắc Đếm Tên Bảo Thủ (Zero False-Positive)
- Chỉ coi một symbol/file/asset là ứng viên chết khi **mọi lần xuất hiện dạng từ trọn vẹn (word boundary) của tên đó đều nằm trong chính định nghĩa của nó**, sau khi đã quét cả file phi-code (`.html`, `.vue`, `.svelte`, `.yaml`, `.yml`, `.json`, `.sql`, `.toml`, `.xml`, template, `README.md`).
- Chấp nhận bỏ sót (*false negative*), tuyệt đối không vu oan (*false positive*).

---

## 2. Ma Trận Phân Tầng 3 Lớp (`Keep` / `Risky` / `Safe`)

### A. Dead Code (Symbols)
- **`Keep` (Bỏ qua tuyệt đối)**:
  - File test, file generated, tên `< 3` ký tự, bắt đầu bằng `__` hoặc `test*`, kết thúc bằng `Test`/`Tests`/`TestCase`/`Spec`.
  - Có `override`, decorator/attribute đăng ký framework (`@Route`, `@Bean`, `@Component`, `@app.get`, `#[tauri::command]`...), hoặc thuộc contract `trait` / `interface` / `protocol` / `impl ... for ...`.
  - Constant/biến top-level khởi tạo có **side-effect** (gọi hàm, `await`, `new`) hoặc nằm lồng trong hàm.
  - Có mẫu ghép tên động theo prefix trong repo (VD: `"handle_" + name`).
  - `export default` (importer có thể đặt tên tùy ý).
- **`Risky` (Chuyển người/Agent phán đoán, không tự cắt mù)**:
  - Public method/member của class có lớp cha (base class có thể gọi hook/template method).
  - Public export khi repo là **thư viện (`--lib`)** (caller nằm ngoài repo).
  - Nằm trong thư mục convention của framework, file config (`settings`, `config`, `defaults`), hoặc file có dynamic lookup (`getattr`, `eval`, reflection).
- **`Safe`**: Phần còn lại (private/internal helper, hàm nội bộ app không ai gọi).

### B. Dead Files
- **`Keep`**: Entry points (`main`, `index`, `app`, `server`, `cli`, `setup`, `mod`, `lib`, `__init__`, `page`, `layout`, `route`, `middleware`, `config`, `*.d.ts`, `*.config.*`, shebang `#!`, `__name__`), thư mục entry/convention (`pages`, `routes`, `migrations`, `alembic`, `controllers`, `workers`, `jobs`, `cron`, `plugins`, `bin`, `scripts`, `public`, `static`, `ci`, `infra`, `docker`).
- **`Risky`**: File nằm ở root repo, trong thư mục có chuỗi đường dẫn được code đọc, hoặc nằm cạnh file chứa dynamic loader (`importlib`, `pkgutil`, `readdirSync`, `import.meta.glob`, `require.context`, `Dir.glob`, `walkdir`).

### C. Unused Dependencies
- **`npm`/`pnpm`/`yarn`/`bun`**: Quét `dependencies` & `devDependencies` (bỏ qua `optionalDependencies`). Giữ lại tooling/plugin/preset/loader/adapter/types (`@types/*`, `eslint*`, `prettier*`, `vite-plugin*`, `@babel/*`, `postcss*`, `tailwindcss*`, `jest*`, `vitest*`, `playwright*`, `ts-node`, `tsx`, `husky`, `turbo`...) và các gói có binary trong `node_modules/<pkg>/package.json#bin` được gọi ở `scripts`/CI.
- **`Cargo.toml`**: Bỏ qua dep `optional = true` hoặc dep được nhắc lại trong `[features]`.
- **`Python` (`pyproject.toml`, `requirements*.txt`)**: Ánh xạ alias tên gói $\leftrightarrow$ tên import trước khi kết luận thừa:
  - `pillow` $\rightarrow$ `PIL` · `pyyaml` $\rightarrow$ `yaml` · `beautifulsoup4` $\rightarrow$ `bs4` · `scikit-learn` $\rightarrow$ `sklearn` · `opencv-python*` $\rightarrow$ `cv2` · `python-dateutil` $\rightarrow$ `dateutil` · `python-dotenv` $\rightarrow$ `dotenv` · `pyjwt` $\rightarrow$ `jwt` · `pymupdf` $\rightarrow$ `fitz` · `pycryptodome` $\rightarrow$ `Crypto` · `psycopg2-binary` $\rightarrow$ `psycopg2` · `python-multipart` $\rightarrow$ `multipart`.
- **`Go`**: Ưu tiên chạy `go mod tidy` rồi verify bằng test (rollback `go.mod`/`go.sum` nếu fail).

### D. Dead & Duplicate Assets
- **Miễn trừ tuyệt đối**: Dự án Unity (`ProjectSettings/`) và Unreal (`*.uproject`) vì asset tham chiếu bằng GUID.
- **`Keep`**: Tên convention (`favicon`, `icon`, `logo`, `og-image`, `apple-touch-icon`, `splash`, `ic_launcher*`, `screenshot`, `banner`, `hero`, `placeholder`, `preview`), thư mục docs/store (`.github`, `docs`, `fastlane`, `metadata`, `screenshots`).
- **Chuỗi động**: Nhận diện prefix đánh số (`sprite_01` $\rightarrow$ `sprite_`, `wallpaper-1600x1200` $\rightarrow$ `wallpaper-`) hoặc folder nội suy (`flags/${code}.svg`) để tránh xóa nhầm.
- **`Risky`**: Asset trong `public/`, `static/`, `www/`, `wwwroot/` (trang ngoài repo có thể link trực tiếp).
- **Asset trùng lặp**: Gom file cùng kích thước (`>= 2 KB`) $\rightarrow$ so hash byte để báo trùng.

---

## 3. Code Clones (Duplicates) & Build Weight (`weigh`)
- **Code Clones**: So sánh khối hàm/file `>= 6` dòng sau khi bỏ whitespace thừa và thay tên định nghĩa trên dòng header (không thay tên trong thân hàm để tránh gộp nhầm hàm gọi khác nhau). Khi hợp nhất: giữ 1 bản chuẩn, chỉ sửa caller, không refactor style lân cận.
- **Build Weight (`weigh`)**:
  - Thư mục mặc định: `dist`, `build`, `out`, `.next`, `public`, `target/release`, `bin/Release`.
  - Kiểm tra 4 chỉ số: (1) Tổng dung lượng & phân rã theo đuôi file, (2) Top 10 file nặng nhất, (3) Tổng dung lượng **source maps (`.map`)** vô tình đóng gói lên prod, (4) File trùng byte (`>= 4 KB`) xuất hiện nhiều lần trong artifact.
