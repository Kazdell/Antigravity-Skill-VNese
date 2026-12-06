---
name: vault-secrets
description: "Quản lý secret HashiCorp Vault (Spring Cloud Vault): spring.config.import, vault kv & chuyển TOKEN sang AppRole."
---

# Vault Secrets (Spring Cloud Vault)

App nạp secret **trước khi tạo context** qua `spring.config.import: vault://secret/<service-name>`. Mỗi key trong KV trở thành 1 property của Spring (vd `spring.datasource.password`, `demo.message`).

**Vault là năng lực dùng chung ở thư viện Core**: starter `spring-cloud-starter-vault-config` (api) + default kết nối (`VaultDefaultsEnvironmentPostProcessor` đọc `$VAULT_URI`/`$VAULT_TOKEN`, đặt `authentication=TOKEN`, `fail-fast=true`, `kv.backend=secret`). Vì vậy **phân hệ KHÔNG cần khai khối `spring.cloud.vault`** — chỉ cần khai báo key-value path riêng của phân hệ:

```yaml
spring:
  config:
    import: "vault://secret/<service-name>"   # phân hệ chỉ cần dòng này
```

Muốn override (vd đổi sang AppRole, đổi uri) thì thêm `spring.cloud.vault.*` ở `application.yml` của phân hệ — sẽ ghi đè default của core. Kết nối: đặt `VAULT_URI`/`VAULT_TOKEN` qua biến môi trường (mặc định `http://127.0.0.1:8200` / `root`).

## Lệnh & giải thích (KV v2 ở mount `secret/`)

```bash
# Đặt sẵn địa chỉ + token để khỏi lặp lại (chỉ trong session shell)
export VAULT_ADDR=http://127.0.0.1:8200
export VAULT_TOKEN=root
#   VAULT_ADDR : URL Vault. VAULT_TOKEN : token xác thực (dev = root).
#   Lệnh 'vault' đọc 2 biến này tự động.

vault kv put secret/<service-name> spring.datasource.password=root demo.message="Hello"
#   kv put <path> k=v ...  : GHI ĐÈ toàn bộ secret tại path (tạo version mới).
#   Mỗi cặp k=v là 1 field. Giá trị có khoảng trắng đặt trong nháy.

vault kv patch secret/<service-name> api.key=abc123
#   kv patch : THÊM/SỬA field mà KHÔNG xoá field cũ (khác put là ghi đè toàn bộ).

vault kv get secret/<service-name>
#   Đọc & in toàn bộ secret tại path.

vault kv get -field=spring.datasource.password secret/<service-name>
#   -field=<key> : chỉ in giá trị của 1 field (tiện cho script).

vault kv delete secret/<service-name>
#   Xoá (soft-delete) version hiện tại của secret.

# Nếu chạy Vault trong Docker (không cài CLI ở host):
docker exec -e VAULT_ADDR=http://127.0.0.1:8200 -e VAULT_TOKEN=root <vault-container> \
  vault kv put secret/<service-name> spring.datasource.password=root
#   exec ... : chạy lệnh vault BÊN TRONG container Vault.
```

## Thêm secret mới cho nghiệp vụ
1. `vault kv patch secret/<service-name> <key>=<value>` (vd `anthropic.api.key=...`).
2. Trong code đọc bằng `@Value("${<key>}")` hoặc `@ConfigurationProperties` — KHÔNG hardcode.
3. Nếu là field nhạy cảm trong log → thêm vào danh sách `sensitive-fields` của cấu hình logging.

## Production: TOKEN → AppRole (không dùng root token)
```yaml
spring.cloud.vault:
  authentication: APPROLE
  app-role:
    role-id: ${VAULT_ROLE_ID}
    secret-id: ${VAULT_SECRET_ID}
```
- Bật KV v2 + TLS; cấp **policy least-privilege** chỉ đọc `secret/<service-name>/*`.
- `role-id`/`secret-id` truyền qua biến môi trường/secret manager, KHÔNG commit.
- Vault production dùng storage bền (Raft/Consul) — KHÔNG dev mode (in-memory).

## Lỗi thường gặp
- App fail boot, log `Vault location ... not found`/timeout → Vault chưa chạy hoặc sai `VAULT_URI`/`token` (do `fail-fast: true`).
- Secret không vào property → sai `backend`/`path` (KV v2 mount `secret`, path `<service-name>`), hoặc key đặt sai tên property.
