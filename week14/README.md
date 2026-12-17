# Week 14 · Spring Boot 智能派单与服务可靠性

[总路线](../docs/java-ai-weekly-roadmap.md) · [知识点](knowledge-notes.md)
· [面试问答](interview-questions.md)

## 本周交付

用 Java 实现业务决策，接入 Python 分类结果，验证模型不可用时工单仍能进入人工队列。
在 `week14/` 下创建 Java 工程，核心文件建议命名为 `TicketRoutingService.java`。

## 实现顺序

1. 在本周目录创建 Java 17 练习工程。用 Spring Boot 3 暴露 `POST /tickets/route`，
   入参 `ticketId`、`text`。使用 DTO 映射上周的响应，
   约定 `model_version` 与 Java 字段的映射。
2. 用 JDK HttpClient 或 Spring HTTP 客户端调用 `/predict`。
   配置地址、连接与请求超时。Java 根据白名单把已确认类别映射到人工团队或业务队列。
3. 将 `review`、未知类别、异常概率、协议损坏、请求超时和下游 503 分别记录原因。
   合法工单在异常时返回 `MANUAL`。空输入直接校验失败，调用数为零。
4. 先写内存队列演示。按工单 ID 原子去重，重复提交同一内容返回原派单结果，
   同 ID 不同内容返回冲突。把请求 ID 透传给 Python，记录延迟、决策和版本。

## 首先跑纯 Java 用例

- Python 返回 `auto / billing / 0.91 / ticket-v1`，目标队列为 `FINANCE`。
- `access` 映射为 `ACCOUNT`，`delivery` 映射为 `LOGISTICS`。
- Python 返回 `review / null / 0.42 / ticket-v1`，转 `MANUAL`。
- 模拟客户端抛出 `HttpTimeoutException`，应记录 `TIMEOUT` 并转 `MANUAL`。

将调用方抽成 `ClassifierClient`，先用固定响应测 `TicketRoutingService`，
再替换成 HTTP 实现。

## 自测清单

- [ ] 用 Week 13 的黄金样例完成一次双进程联调，比较 Python 标签与 Java 最终队列，
  复核响应的版本字段。
- [ ] 模拟延迟超过预算和服务停止。Java 返回人工队列及不同原因，
  恢复后新请求可自动处理。
- [ ] 并发发送 10 个相同 ID，队列只出现一条记录。
  明确内存去重只覆盖当前进程，画出数据库唯一约束和事务方案。

## 离线练习与排错

Spring 依赖不全时先用 Java record、内存 Map 和假客户端验证路由，再接 JDK HttpClient。
准备好 Maven 缓存后运行 `mvn -o test`。

复盘时写下输入、实际输出和一个需要解释的差异。

[复盘模板](../docs/weekly-review-template.md)
[上一周](../week13/README.md) · [下一周](../week15/README.md)
