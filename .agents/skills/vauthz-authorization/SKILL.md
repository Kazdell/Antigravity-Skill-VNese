---
name: vauthz-authorization
description: "Phân quyền động Vauthz trong Spring Boot/Core: @VauthzCheck/@VauthzBulkCheck, VauthzService, UserKeyProvider."
---

# Vauthz — Phân quyền động

Dùng module Vauthz của thư viện Core thay vì tự viết logic check quyền. Bật bằng `vauthz.enabled=true` + cấu hình PDP/API key (qua **Vault** ở prod).

## 1) Khai báo `UserKeyProvider` (bắt buộc — cho biết user hiện tại là ai)
```java
@Bean
public UserKeyProvider userKeyProvider() {
    return () -> UserContextUtils.getCurrentUserOptional()
            .map(BaseUserDetail::getPreferredUsername)
            .orElse("anonymous");
}
```

## 2) Kiểm tra bằng annotation (khai báo, ngắn gọn)
```java
@VauthzCheck(action = "read", resource = "product")
public List<Product> getAll() { ... }

@VauthzCheck(action = "update", resource = "product", instance = "id")        // id lấy từ tham số method
public Product update(UUID id, UpdateRequest req) { ... }

@VauthzCheck(action = "delete", resource = "product", instance = "req.productId")  // dot notation lấy từ field
public void delete(DeleteRequest req) { ... }

// Hàng loạt: 1 item bị từ chối → cả request reject (ForbiddenException)
@VauthzBulkCheck(action = "delete", resource = "product", instances = "ids")
public void deleteAll(List<UUID> ids) { ... }
```

## 3) Kiểm tra thủ công (`VauthzService`)
```java
vauthzService.authorize("delete", "product", productId.toString());   // ném ForbiddenException nếu không có quyền
Set<String> allowed = vauthzService.getAllowedInstances("product");   // các instance user được phép
boolean[] r = vauthzService.bulkCheck("read", "product", productIds); // boolean[] tương ứng từng id
```

## 4) Đồng bộ Vauthz sau commit (không block request)
```java
vauthzEventPublisher.publishResourceCreated(this, "product", product.getId().toString());
vauthzEventPublisher.publishResourceDeleted(this, "product", id.toString());
```

## Cấu hình & lệnh
```yaml
vauthz:
  enabled: true
  api-key: ${VAUTHZ_API_KEY}     # qua Vault ở prod
  api-url: ${VAUTHZ_API_URL}     # Management API
  pdp-url: ${VAUTHZ_PDP_URL}     # Policy Decision Point
  tenant: <tenant-name>
```
```bash
# Đưa api-key của Vauthz vào Vault (không hardcode)
vault kv patch secret/<service-name> vauthz.api-key=<key>
#   kv patch : thêm/sửa field, giữ field cũ.

# Kiểm tra PDP sống chưa (core tự health-check lúc boot, log cảnh báo nếu chết)
curl -s "$VAUTHZ_PDP_URL/health"
#   -s : silent (không in progress bar). Trả 200 nếu PDP OK.
```

## Lưu ý
- DEMO tắt Vauthz (`vauthz.enabled=false`) + loại khỏi component-scan vì cần PDP/API key thật. Bật lại khi tích hợp thật.
- Lỗi từ `VauthzService` map qua i18n (`VauthzErrorConstants`) — service tiêu thụ có thể override message.
- Ở prod: chặn các endpoint quản trị `/admin/vauthz/**` từ ngoài qua API gateway; bật `vauthz.sync.secret`.
