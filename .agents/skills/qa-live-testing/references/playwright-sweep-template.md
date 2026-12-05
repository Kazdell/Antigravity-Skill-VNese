# Playwright Route Sweep Template (Global Runner + `.tmp-audit/` Cô Lập)

Mẫu chuẩn để quét song song (`--workers=4..6`) toàn bộ màn hình/route của ứng dụng web mà **không chạm `package.json`/lockfile** và **không xả rác vào Git**.

---

## 1. Chuẩn Bị Môi Trường Chạy (Local vs Global + `.git/info/exclude`)

```powershell
# 1. Tạo thư mục tạm & ẩn khỏi Git repo cục bộ (không sửa .gitignore chung)
New-Item -Force -ItemType Directory ".tmp-audit\screenshots" | Out-Null
$excludeFile = ".git\info\exclude"
if ((Test-Path $excludeFile) -and -not (Select-String -Path $excludeFile -Pattern "^\.tmp-audit/?$" -Quiet)) {
  Add-Content $excludeFile "`n.tmp-audit/"
}

# 2. Chọn runner: ưu tiên @playwright/test sẵn của repo; nếu chưa có thì dùng bản Global
$localPw = ".\node_modules\.bin\playwright.cmd"
if (Test-Path $localPw) {
  $PW_CMD = $localPw
} else {
  $env:NODE_PATH = (npm root -g).Trim()
  $PW_CMD = "playwright"
}
```

---

## 2. Cấu Hình Cô Lập (`.tmp-audit/playwright.sweep.config.cts`)

*(Dùng đuôi `.cts` + `require('@playwright/test')` để chạy mượt qua `NODE_PATH` ngay cả trên repo `"type": "module"`.)*

```ts
const path = require('node:path');
const { defineConfig } = require('@playwright/test');

const BASE_URL = process.env.SWEEP_BASE_URL || 'http://localhost:4200';
const AUTH_STATE = path.join(__dirname, 'storageState.json');
const HAS_AUTH_SETUP = process.env.SWEEP_AUTH === '1';

module.exports = defineConfig({
  testDir: __dirname,
  outputDir: path.join(__dirname, 'test-results'),
  workers: Number(process.env.SWEEP_WORKERS || 6),
  retries: 0,
  timeout: 25_000,
  reporter: [['list']],
  use: {
    baseURL: BASE_URL,
    headless: true,
    video: 'off',
    trace: 'off',
    screenshot: 'only-on-failure',
  },
  projects: HAS_AUTH_SETUP
    ? [
        { name: 'setup', testMatch: /auth\.setup\.cts$/ },
        {
          name: 'sweep',
          testMatch: /route-sweep\.spec\.cts$/,
          dependencies: ['setup'],
          use: { storageState: AUTH_STATE },
        },
      ]
    : [{ name: 'sweep', testMatch: /route-sweep\.spec\.cts$/ }],
});
```

---

## 3. Đăng Nhập 1 Lần (`.tmp-audit/auth.setup.cts` — chỉ tạo khi cần auth)

```ts
const path = require('node:path');
const { test: setup } = require('@playwright/test');

setup('authenticate once', async ({ page }) => {
  await page.goto('/login');
  // Điền selector & biến môi trường tài khoản test của dự án (cấm hardcode mật khẩu thật)
  await page.fill('input[name="username"]', process.env.SWEEP_USER || '');
  await page.fill('input[name="password"]', process.env.SWEEP_PASS || '');
  await Promise.all([
    page.waitForURL((u) => !u.pathname.includes('/login'), { timeout: 15_000 }),
    page.click('button[type="submit"]'),
  ]);
  await page.context().storageState({ path: path.join(__dirname, 'storageState.json') });
});
```

---

## 4. Kịch Bản Quét Song Song (`.tmp-audit/route-sweep.spec.cts`)

```ts
const fs = require('node:fs');
const path = require('node:path');
const { test, expect } = require('@playwright/test');

// Điền danh sách route trích từ router dự án (route động phải dùng ID thật lấy từ API list/fixture)
const ROUTES = ['/', '/dashboard'];
const IGNORE_URL_RE = /favicon\.ico|google-analytics|doubleclick|sentry\.io/i;
const ROOT_SELECTOR = '#root, app-root, #app, main';
const CRASH_TEXT_RE = /Application error|Something went wrong|ChunkLoadError|Cannot read propert/i;
const REPORT_PATH = path.join(__dirname, 'error-report.md');

// Khởi tạo báo cáo sạch đầu lượt chạy (chỉ worker 0 reset file nếu cần; gom kết quả dạng append dòng)
function recordFailure(route, details) {
  const safeBlock = `\n### FAIL: \`${route}\`\n${details.map((d) => `- ${d}`).join('\n')}\n`;
  fs.appendFileSync(REPORT_PATH, safeBlock, 'utf8');
}

// Circuit Breaker: kiểm tra 1 route gốc trước khi đánh giá diện rộng
test.beforeAll(async ({ request }) => {
  if (!fs.existsSync(REPORT_PATH)) {
    fs.writeFileSync(REPORT_PATH, `# Playwright Route Sweep Report\n`, 'utf8');
  }
  const probe = await request.get(ROUTES[0]).catch((err) => ({ status: () => 0, msg: err.message }));
  if (probe.status() === 0 || probe.status() >= 502) {
    throw new Error(`CIRCUIT_BREAKER_OPEN: Health probe ${ROUTES[0]} returned HTTP ${probe.status()}. Check dev server / API gateway.`);
  }
});

for (const route of ROUTES) {
  test(`sweep ${route}`, async ({ page }, testInfo) => {
    const errors = [];
    page.on('pageerror', (err) => errors.push(`[pageerror] ${err.message}`));
    page.on('console', (msg) => {
      if (msg.type() === 'error') errors.push(`[console.error] ${msg.text().slice(0, 300)}`);
    });
    page.on('response', (res) => {
      if (res.status() >= 400 && !IGNORE_URL_RE.test(res.url())) {
        errors.push(`[HTTP ${res.status()}] ${res.request().method()} ${res.url()}`);
      }
    });

    await page.goto(route, { waitUntil: 'domcontentloaded' });
    await page.waitForLoadState('networkidle', { timeout: 8000 }).catch(() => {});

    const rootText = (await page.locator(ROOT_SELECTOR).first().innerText().catch(() => '')).trim();
    if (!rootText) errors.push('[blank-screen] Root container rendered empty text');
    if (CRASH_TEXT_RE.test(rootText)) errors.push('[crash-boundary] Error boundary text detected');

    if (errors.length > 0) {
      const shotPath = path.join(__dirname, 'screenshots', `${route.replace(/[^a-z0-9]+/gi, '_') || 'home'}.png`);
      await page.screenshot({ path: shotPath, fullPage: false }).catch(() => {});
      errors.push(`[screenshot] ${shotPath}`);
      recordFailure(route, errors);
      expect(errors, `Route ${route} failed:\n${errors.join('\n')}`).toEqual([]);
    }
  });
}
```

---

## 5. Lệnh Chạy & Thu Gọn Log (`<= 8.8 KB`)

```powershell
if (Test-Path ".tmp-audit\error-report.md") { Remove-Item ".tmp-audit\error-report.md" -Force }
$env:SWEEP_BASE_URL = "http://localhost:<PORT>"
& $PW_CMD test -c ".tmp-audit\playwright.sweep.config.cts" --workers=6 --reporter=list 2>&1 | Select-Object -Last 35
```
*(Đọc duy nhất `.tmp-audit/error-report.md` sau khi chạy; chỉ đọc tối đa `1–2` ảnh khi lỗi thuộc về bố cục UI và context `< 150k` tokens.)*
