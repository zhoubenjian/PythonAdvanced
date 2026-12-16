# Week 08 Spring Boot 接入 Python 问答知识点

[返回任务](README.md)

## Java 和 Python 的职责

Java 复用鉴权、业务 API、限流和可观测能力。Python 调用检索和模型生态。
两端约定协议，便于独立测试和替换实现。

## HTTP Client 与 DTO

复用 HTTP Client 连接管理。用 DTO 约束响应类型，并验证关键字段存在。
记录下游异常原因时避免在对外响应回显堆栈。

## 端到端调用标识

Java 生成或规范化请求 ID，再传给 Python。两端日志可按同一个 ID 拼接出一条调用链。
