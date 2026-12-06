---
name: quartz-scheduler
description: "Lập lịch Quartz trong Spring Boot/Core: bật quartz.enabled (JDBC store + Liquibase QRTZ_*), viết Job/Trigger."
---

# Quartz Scheduler

**Mô hình Hybrid**: *khả năng* ở thư viện Core, *công việc (Job/Trigger)* ở phân hệ.

- **Core cung cấp**: starter Quartz + Liquibase (api), changelog tạo bảng `QRTZ_*` dùng chung của Core (context `quartz`), và `QuartzDefaultsEnvironmentPostProcessor` — cầu nối **1 công tắc**.
- **Phân hệ chỉ cần**: bật `quartz.enabled=true`, `<include>` changelog Quartz của core vào master changelog của phân hệ, và viết Job/Trigger.

## Bật Quartz — 1 công tắc

```yaml
# application.yml của phân hệ
spring:
  liquibase:
    enabled: true
    change-log: <classpath-trỏ-tới-file-db-changelog-master-của-phân-hệ>
quartz:
  enabled: ${QUARTZ_ENABLED:true}     # CÔNG TẮC DUY NHẤT
```

Trong file master changelog của phân hệ, khai báo thẻ `<include>` nạp file changelog `quartz-tables.xml` từ classpath của thư viện Core.

Khi `quartz.enabled=true`, **core tự đặt** (không cần khai tay):
- `spring.quartz.job-store-type=jdbc` (lưu job/trigger vào DB → sống sót restart)
- `spring.quartz.jdbc.initialize-schema=never` (schema do Liquibase tạo, không để Spring tạo)
- `org.quartz.scheduler.instanceId=AUTO` + `jobStore.isClustered=true` (chạy nhiều instance không trùng job)
- nối `quartz` vào `spring.liquibase.contexts` → **Liquibase tự tạo 11 bảng QRTZ_***

Khi `quartz.enabled=false` → `spring.liquibase.contexts=base` (bỏ `quartz`) → changeSet bị filter, **KHÔNG tạo bảng**, không scheduler.

## Viết Job + Trigger (ở phân hệ)

```java
@Slf4j
@PersistJobDataAfterExecution
@DisallowConcurrentExecution                 // không chạy song song cùng job
public class SampleQuartzJob implements org.quartz.Job {
    @Override public void execute(JobExecutionContext ctx) {
        log.info("[SampleQuartzJob] chạy lúc {}", OffsetDateTime.now(AppConstant.ZONE_VN));
        // logic nghiệp vụ định kỳ
    }
}
```

```java
@Configuration
@ConditionalOnProperty(name = "quartz.enabled", havingValue = "true")  // chỉ tạo khi bật
public class SampleQuartzConfig {

    @Bean public JobDetail sampleJobDetail() {
        return JobBuilder.newJob(SampleQuartzJob.class)
                .withIdentity("sampleJob", "<service-group>")
                .storeDurably().requestRecovery()         // requestRecovery: chạy lại nếu instance chết (cluster)
                .build();
    }

    @Bean public Trigger sampleJobTrigger(JobDetail sampleJobDetail) {
        return TriggerBuilder.newTrigger().forJob(sampleJobDetail)
                .withIdentity("sampleTrigger", "<service-group>")
                .withSchedule(SimpleScheduleBuilder.simpleSchedule()
                        .withIntervalInSeconds(15).repeatForever())   // mỗi 15s
                .build();
    }
}
```

**Cron thay vì interval** — đổi `withSchedule`:
```java
.withSchedule(CronScheduleBuilder.cronSchedule("0 0 2 * * ?"))   // 02:00 mỗi ngày
```
> Spring Boot `QuartzAutoConfiguration` tự lên lịch mọi bean `JobDetail` + `Trigger`. Không cần tự gọi `scheduler.scheduleJob`.

## Lệnh & giải thích (kiểm chứng)

```bash
# 1) Bảng QRTZ_* đã được Liquibase tạo chưa?
docker exec <mariadb-container> mariadb -uroot -proot -e "SHOW TABLES IN <db_name> LIKE 'QRTZ%';"
#   SHOW TABLES ... LIKE 'QRTZ%' : liệt kê bảng tên bắt đầu QRTZ → kỳ vọng 11 bảng.

# 2) Job/Trigger đã lưu vào JDBC store?
docker exec <mariadb-container> mariadb -uroot -proot -e \
  "SELECT JOB_NAME FROM <db_name>.QRTZ_JOB_DETAILS; \
   SELECT TRIGGER_NAME, TRIGGER_STATE FROM <db_name>.QRTZ_TRIGGERS;"
#   TRIGGER_STATE = WAITING/ACQUIRED/EXECUTING là bình thường.

# 3) Job có fire không? (kiểm tra trong output log của ứng dụng/container)
docker compose logs app | grep SampleQuartzJob

# 4) Liquibase có chạy changeset quartz không? (lúc boot)
docker compose logs app | grep -iE "Running Changeset.*quartz|Filtered out"
#   'Running Changeset ... quartz-tables'  -> đã chạy (quartz bật)
#   'Filtered out: 1'                      -> bị bỏ qua (quartz tắt) - đúng

# 5) Tắt Quartz để kiểm tra toggle (chạy tại thư mục gốc của phân hệ)
QUARTZ_ENABLED=false ./gradlew bootRun
#   biến môi trường phủ ${QUARTZ_ENABLED:true} → không tạo bảng QRTZ, không job.
```

## Lưu ý
- **Bảng QRTZ_* theo vendor**: changelog core hiện dùng DDL **MariaDB**. DB khác (Oracle…) cần bản DDL tương ứng + chọn theo vendor.
- **Liquibase phải chạy TRƯỚC scheduler**: Spring Boot đã đảm bảo (`QuartzAutoConfiguration @AutoConfigureAfter LiquibaseAutoConfiguration`) — bảng có sẵn trước khi scheduler khởi động.
- **Cluster**: nhiều instance cùng `job-store=jdbc` + `isClustered=true` → chỉ 1 instance chạy mỗi lần fire (chống trùng). Cần đồng bộ giờ máy (NTP).
- **Template**: nên để mặc định `quartz.enabled=false` cho phân hệ không cần scheduler; bật khi thực sự dùng.
- `ddl-auto` KHÔNG tạo được bảng QRTZ (không phải JPA entity) → bắt buộc Liquibase (cách này) hoặc `spring.quartz.jdbc.initialize-schema`.
