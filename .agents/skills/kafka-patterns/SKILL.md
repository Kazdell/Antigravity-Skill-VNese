---
name: kafka-patterns
description: "Kafka trên Spring Boot/Core: producer kế thừa BaseProducerService (prefix env), @KafkaListener & xử lý lỗi."
---

# Kafka Patterns

## Producer — kế thừa `BaseProducerService<T>` của core
Topic tự thêm prefix theo `APP_ENVIRONMENT` (dev_/sit_/prod_) qua `EnvPrefixProvider`.

```java
@Component
public class SampleProducer extends BaseProducerService<SampleMessage> {
    public SampleProducer(KafkaTemplate<String, SampleMessage> kt, EnvPrefixProvider env) {
        super(kt, env);                                   // constructor có EnvPrefixProvider (khuyến nghị)
    }
    @Override protected String getTopicName() { return "<service>_sample_save"; } // -> dev_<service>_sample_save
    @Override protected void handleFailure() { log.error("Gửi sample thất bại"); }
}

// Dùng:
producer.send(msg);                       // gửi tới getTopicName()
producer.send(msg, Map.of("trace", id));  // kèm header
producer.send("other-topic", msg);        // gửi tới topic chỉ định
```

## Consumer — `@KafkaListener`, manual ack
```java
@Slf4j @Component @RequiredArgsConstructor
public class SampleKafkaConsumer {
    @KafkaListener(topics = "${kafka.topic.sample:sample-topic}",
                   groupId = "${kafka.consumer.group-id:default-group}",
                   containerFactory = "kafkaListenerContainerFactory")
    public void consume(@Payload String message, Acknowledgment ack) {
        try {
            // xử lý nghiệp vụ
            ack.acknowledge();                 // commit offset khi xử lý xong
        } catch (Exception e) {
            log.error("Lỗi xử lý message Kafka", e);   // KHÔNG ack → message retry theo config
        }
    }
}
```

## Cấu hình & an toàn
- An toàn gửi (không mất/không nhân đôi): `spring.kafka.producer.acks=all` + `properties.enable.idempotence=true`.
- Demo tắt listener tự khởi động: `spring.kafka.listener.auto-startup=false`. Bật khi cần consume thật.
- Bảo mật kết nối (core `KafkaSecurityConfig`): `kafka.security.mode = PLAINTEXT|SASL_PLAIN|SASL_SCRAM`, username/password/SSL qua **Vault**.

## Lệnh & giải thích (test nhanh với Kafka trong Docker)
```bash
# Liệt kê topic
docker exec <kafka-container> kafka-topics.sh --bootstrap-server localhost:9092 --list
#   --bootstrap-server : địa chỉ broker. --list : in danh sách topic.

# Đẩy 1 message để test consumer
echo '{"id":"1","name":"test"}' | \
  docker exec -i <kafka-container> kafka-console-producer.sh --bootstrap-server localhost:9092 --topic dev_<service>_sample_save
#   kafka-console-producer : đọc stdin, mỗi dòng = 1 message gửi vào --topic.
#   -i : giữ stdin mở cho lệnh trong container.

# Đọc message từ đầu topic để kiểm tra producer
docker exec <kafka-container> kafka-console-consumer.sh --bootstrap-server localhost:9092 \
  --topic dev_<service>_sample_save --from-beginning --timeout-ms 5000
#   --from-beginning : đọc từ offset 0. --timeout-ms : tự thoát sau N ms không có message.
```

## Checklist
- [ ] Producer kế thừa `BaseProducerService<T>`, dùng constructor có `EnvPrefixProvider`
- [ ] Consumer manual ack, không ack khi lỗi (để retry); log kèm exception
- [ ] Topic đặt theo convention `<service>_<domain>_<action>`; nhớ prefix môi trường tự thêm
- [ ] Secret SASL/SSL qua Vault, không hardcode
