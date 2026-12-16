# Week 08 Spring Boot 接入 Python 问答

[总路线](../docs/java-ai-weekly-roadmap.md) · [知识点](knowledge-notes.md) · [面试题与参考答案](interview-questions.md)

## 本周目标

做出 Java + AI 的第一个完整链路，沿用 Java 熟悉的接口和配置方式。

## 交付物

新增练习工程 `java_ai_gateway/`，实现 `/api/knowledge/ask`，调用 Python `/ask`。

## 开发任务

1. 用熟悉的 Spring Boot 版本建立 Controller、Service 和 HTTP Client 层，用 DTO 映射
   `question`、`status`、`answer`、`citations` 和 `request_id`。
2. Java 网关接收客户端请求，做输入校验，通过配置读取 Python 基础地址，例如
   `http://127.0.0.1:8000`。连接超时与请求超时分别设置，先记录默认值。
3. 将 Python 拒答原样映射成业务状态。用本地替身或固定响应测试正常、拒答、下游不可达。
   Java 对客户端给出清晰错误码，内部调用细节保留在日志。
4. 联调 Java 和 Python 两个进程。分别直接调用 Python 和经过 Java 调用一次，核对答案和
   引用页码。

## 验收清单

- [ ] 用 `mvn -o test` 跑已有依赖下的 Java 测试。先启动 Python、再启动 Java，以 HTTP
  请求拿到相同的引用页码。
- [ ] 把 Python 停掉，再请求 Java，得到可识别的下游不可用结果。
  重启后正常请求可恢复。
- [ ] 替身返回不合法 JSON 时走下游协议错误路径，验证客户端收到稳定的错误结构。

## 内网练习

缺 Spring Boot 时，先用 JDK 17 的 `java.net.http.HttpClient` 和固定 JSON 做最小调用。
补齐依赖后把配置、DTO 和错误映射接到应用里。

## 复盘记录

用 [周复盘模板](../docs/weekly-review-template.md) 记录命令、实际结果和一个失败用例。
提交前确认文档中的完成状态和自己跑出的结果一致。
