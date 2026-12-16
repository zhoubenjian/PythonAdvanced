# Week 07 用 FastAPI 暴露问答服务

[总路线](../docs/java-ai-weekly-roadmap.md) · [知识点](knowledge-notes.md) · [面试题与参考答案](interview-questions.md)

## 本周目标

把 Python 命令行链路变成有明确契约的本地 HTTP 服务。

## 交付物

`rag_demo/api.py` 提供 `/health` 和 `POST /ask`，为 Java 接入准备请求响应样例。

## 开发任务

1. 用 FastAPI 的 lifespan 在进程启动时加载一次索引。在依赖准备完成后提供就绪状态。
   索引缺失时选择清晰的启动失败行为，并记录排查命令。
2. 用 Pydantic 定义 `question`，校验去除首尾空白后仍有内容，长度上限先定为 500 字符。
   给成功和拒答约定同一响应结构。
3. 响应示例使用 `status=answered` 或 `insufficient_evidence`，包含 `answer`、
   `citations` 和 `request_id`。每条引用有 `chunk_id` 和 `page`。
   业务拒答返回 200，空白输入返回 422。
4. 在服务中调用本地回答器。写 HTTP 测试或用 curl 保存四种请求结果，为 Week 08 准备固定
   JSON 样例。

## 验收清单

- [ ] 在仓库根目录用 `python -m uvicorn rag_demo.api:app --host 127.0.0.1 --port 8000`
  启动实现后的服务。
- [ ] 验证健康检查、正常问答、手册外拒答、纯空白输入。正常答案至少有一条合法引用，拒答
  返回空引用列表。
- [ ] 连续发送两次请求，确认日志里只有一次索引加载，且两次查询都能返回。

## 内网练习

缺 FastAPI 时先保存请求和响应 JSON 样例，在 Python CLI 实现相同的校验。
依赖补齐后再验收 HTTP 状态码和生命周期。

## 复盘记录

用 [周复盘模板](../docs/weekly-review-template.md) 记录命令、实际结果和一个失败用例。
提交前确认文档中的完成状态和自己跑出的结果一致。
