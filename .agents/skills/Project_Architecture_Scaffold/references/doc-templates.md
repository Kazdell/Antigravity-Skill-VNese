# Doc Templates — FUNCTIONS.md & CLASS_MAP.md

> Templates bắt buộc dùng khi document kết quả RE.
> Sau khi tìm được offset hoặc hàm → ghi vào đây NGAY, không để quên.

---

## FUNCTIONS.md — Template Đầy Đủ

File path: `docs/functions/FUNCTIONS.md`

```markdown
# FUNCTIONS.md — {GameName} v{version}

---

### [TênHàm] — [Class::Method hoặc Script/path.gd]

| Field              | Value                                              |
|--------------------|----------------------------------------------------|
| **Class / Script** | `PlayerInfo` / `PlayerInfo.gd`                     |
| **Method**         | `set_currency(amount: int)`                        |
| **Address**        | `GameAssembly.dll + 0x3A8` (IL2CPP) / N/A (GDScript)|
| **Return type**    | `void`                                             |
| **Found via**      | dump.cs / Ghidra / x64dbg HW BP / Source read      |
| **Game version**   | v1.4.2                                             |
| **Server validated?** | ✅ YES — sync sau 30s / ❌ NO — local only        |

**Mô tả ngắn**:
Được gọi mỗi khi game cập nhật currency của player. `amount` là giá trị mới (absolute, không phải delta).

**Hook pattern (Track B — C++)**:
\`\`\`cpp
typedef void(*t_SetCurrency)(void* instance, int amount);
t_SetCurrency o_SetCurrency = nullptr;

void hk_SetCurrency(void* instance, int amount) {
    if (g_settings.infinite_money) amount = 999999;
    o_SetCurrency(instance, amount);
}
// Init: MH_CreateHook((LPVOID)(base + OFFSET_SET_CURRENCY), &hk_SetCurrency, ...)
\`\`\`

**Patch pattern (Track C — GDScript)**:
\`\`\`gdscript
# PlayerInfo.gd — hàm gốc tìm thấy tại dòng ~450
func set_currency(amount: int):
    if ModMenu.infinite_money:
        amount = 999999
    # ... original logic giữ nguyên bên dưới
\`\`\`

**Network calls liên quan**:
- `HTTPRequestSave.gd::save_to_server()` được trigger sau call này
- Payload: `{ "currency": <amount> }` → server reject nếu > threshold

**Ghi chú / Cảnh báo**:
- Server validate max currency = 10,000,000 → set cao hơn sẽ bị reject
- Gọi hàm này quá nhanh (< 100ms) → trigger rate limit
```

---

## CLASS_MAP.md — Template Đầy Đủ

File path: `docs/functions/CLASS_MAP.md`

```markdown
# CLASS_MAP.md — {GameName} v{version}

## Tổng quan Class Hierarchy (quan trọng nhất)

\`\`\`
GameManager             ← Singleton. Entry point chính.
  └── player_info       : PlayerInfo*   (offset 0x1C0)

PlayerInfo              ← Main data class. Chứa toàn bộ player state.
  ├── currency          : int           (offset 0x3A8)
  ├── health            : float         (offset 0x48)
  ├── max_health        : float         (offset 0x4C)
  ├── level             : int           (offset 0x60)
  └── inventory         : Array*        (offset 0x2B0)

SaveLoad                ← Handles save/load logic.
  ├── save_to_server()                  → Network POST
  └── load_from_server()               → Network GET

NetworkManager          ← Tất cả HTTP requests đi qua đây.
  ├── base_url          : String
  └── request_queue     : Queue<Request>
\`\`\`

---

## Pointer Chains (đường đi đến từng value)

### Currency:
\`\`\`
[GameManager base] + 0x1C0  →  PlayerInfo*
[PlayerInfo*]      + 0x3A8  →  int currency
\`\`\`

### Health:
\`\`\`
[GameManager base] + 0x1C0  →  PlayerInfo*
[PlayerInfo*]      + 0x48   →  float health
\`\`\`

---

## C++ Traversal Code

\`\`\`cpp
// Lấy currency
uintptr_t player   = SafeReadPtr(game_manager_base + OFFSET_PLAYER_INFO);
int       currency = SafeRead<int>(player + OFFSET_CURRENCY);

// Set currency
SafeWrite<int>(player + OFFSET_CURRENCY, 999999);
\`\`\`

## GDScript Access Pattern (Track C)

\`\`\`gdscript
# Truy cập từ bất kỳ script nào
var player_info = GameManager.player_info      # Singleton access
player_info.currency = 999999
\`\`\`

---

## Versionining Log

| Version | Thay đổi                                       | Date       |
|---------|------------------------------------------------|------------|
| v1.4.2  | Baseline — currency offset 0x3A8               | 2026-07-30 |
| v1.5.0  | currency offset đổi sang 0x3B0 (game update)  | TBD        |
```

---

## PATCH_LOG.md — Template (Track C only)

File path: `src/patches/PATCH_LOG.md`

```markdown
# PATCH_LOG.md — {GameName}

Ghi lại tất cả những gì đã được modify trong source patch.

---

## [YYYY-MM-DD] v{game_version}

### File: `PlayerInfo.gd`
- **Dòng 452**: `set_currency(amount)` → thêm ModMenu check
- **Dòng 891**: `set_health(amount)` → thêm god_mode check

### File: `Config.gd`
- **Dòng 12**: `MAX_CURRENCY = 10000000` → đổi thành `999999999`

### Lý do:
Currency cap quá thấp, patch để tăng giới hạn local display.
Server validate vẫn giới hạn ở 10M nhưng không crash.

### Test status: ✅ Verified trên v1.4.2
```
