# 六次练习 · 从写 Skill 到 Java 联调

[运行入口](README.md) · [知识点](knowledge-notes.md) · [常见问题](faq.md)

前两次可以完全离线。每次先写一个预期失败的用例，再改实现，最后跑全量测试。
已运行的用例用作回归基线，待实现的功能在对应小节说明。

## 01　改进技能触发条件（约 30 分钟）

运行 `python -m agent_demo "我的包裹到哪了？"`，对照修改前后的结果。
两次都返回 `clarify`，但用户收到的提示不同。

| 订单关键词 | 命中的技能 | 停止原因 | 工具调用次数 |
| --- | --- | --- | ---: |
| 加入「包裹」前 | 无 | `no_skill` | 0 |
| 加入「包裹」后 | `order-status` | `order_id` | 0 |

1. 在 [test_agent.py](tests/test_agent.py) 加入下方测试，锁定当前行为。
2. 对照[订单技能](skills/order-status/SKILL.md)和[匹配逻辑](catalog.py)，
   解释为什么只改正文不会改变离线版的技能选择。
3. 添加反例「Python 如何打包项目？」。预期不命中订单技能。
   再用「查包裹和 C# 装箱」验证多意图歧义，预期不调用工具。
4. 将正例加入 [cases.jsonl](cases.jsonl)，使用新的 id。
   比较修改前后的 `skill`、`stop_reason` 和 `trace`。

```python
def test_parcel_needs_order_id():
    reply = run("我的包裹到哪了？", user_id="U1")
    assert reply["skill"] == "order-status"
    assert reply["status"] == "clarify"
    assert reply["stop_reason"] == "order_id"
    assert reply["trace"] == []
```

只断言 `clarify` 无法发现问题。未找到技能和已识别意图但缺参数都可能要求澄清。
再试一句「我买的东西什么时候能送到？」，结合[路由扩展方案](faq.md)
第 12 节分析关键词匹配的局限。

## 02　独立新增一个 Skill（约 60 分钟）

设计 `service-hours`，回答「人工客服几点上班？」。
使用合成规则，工作日 09:00 至 18:00，时区为北京时间，节假日信息未知。

- [x] 新建 `skills/service-hours/SKILL.md`，填写 name、description、
  metadata.keywords、调用步骤和缺数据时的处理方式。
- [x] 单独加入文件后执行 `--list`，确认能发现技能。
  绑定前，「人工客服几点上班？」匹配 `service-hours`，返回 `unbound_skill`，
  `trace` 为空。绑定过程见[常见问题](faq.md)第 9 节。
- [x] 在 [tools.py](tools.py) 实现只读的 `get_hours(*, question: str)`。
  返回结构参考 `result()`，节假日未知时返回 `insufficient_evidence`。
- [x] 在 [agent.py](agent.py) 绑定技能与工具，并增加分发分支。
  选择时只传原问题，模型不能替换问题。新增技能无需改规则决策器。
  正常查询的 `trace` 应只有一次 `get_hours`。修改请求在调用前拒绝，
  返回 `read_only`，`trace` 为空。
- [x] 对正常查询、节假日未知、工具抛出 `TimeoutError` 分别编写测试。
- [ ] 为「查订单和客服时间」补自动化测试，验证系统优先澄清且两个工具都不执行。

进阶时将三个分支重构为工具注册表。对照 Java 的策略接口与 Map 注入，
写出新增第四个工具时仍需改动的位置。避免通过字符串动态执行任意函数。

## 03　工具调用与决策循环（约 60 分钟）

手写一个 `Callable[[Context], dict]` 并传给 `run(..., planner=...)`。
参考测试里的 `Mock(side_effect=...)`，让每次调用依次返回不同动作。

| 模拟动作序列 | 预期停止原因 | 工具次数 |
| --- | --- | ---: |
| 合法 call，finish | finished | 1 |
| 连续两次相同 call | duplicate_call | 1 |
| 未查询就 finish | invalid_action | 0 |
| 提交额外 user_id | invalid_action | 0 |
| 决策器超时 | planner_error | 0 |
| 合法 call，步数上限为 1 | step_limit | 1 |

再选一个本机模型运行相同题集。记录模型名称、调用耗时和失败样本。
区分无法解析的 JSON、格式可解析但动作不允许、合法动作但工具失败。

## 04　多轮澄清与短期记忆（约 90 分钟）

第一轮 U1 询问「查一下物流」，第二轮只补充「0042」。
从一次请求扩展到多轮会话。明确规定仅等待订单号时才允许补全前缀。
用合成时间或可注入时钟测试过期行为。

- [ ] 按用户和会话组合键保存待补字段、过期时间。完成或取消后清理状态。
- [ ] 同一用户换会话、不同用户同会话号、过期后再发四位数字，都不能续接。
- [ ] 未确认归属前禁止查单。不要把上次订单详情作为下次请求的授权依据。

## 05　MCP 和 Spring Boot（建议分两次练习）

先把 [RAG 专题 05](../rag_demo/step05/README.md) 的 HTTP 客户端思路迁移过来。
计划用 FastAPI 暴露 `POST /agent/run`，由 Java 服务认证并传递可信用户身份。
外部请求只包含问题与会话号。用 DTO 映射业务状态、回答、引用和请求编号。
工具细节保留在内部日志，记录请求耗时，避免对外暴露原始异常。

再把合成的营业时间查询做成 MCP 只读工具。先用标准输入输出连接本地服务，
完成工具发现、检查输入模式、发起调用、处理超时和工具错误。
将协议适配放在工具层，保留原来的授权和次数限制。
可参考 [Spring AI MCP 示例](https://github.com/spring-projects/spring-ai-examples/tree/main/model-context-protocol)。

验收时用同一道题对比直接函数调用、MCP 调用与 Java 经 HTTP 的结果。
拔掉下游后，应能区分资料不足、服务不可用和参数错误。
没有 SDK 时先画时序图和准备固定响应，实际联调结果留空。

## 06　系统验收（约 60 分钟）

冻结一组没有用于调关键词的题目，包含正常、歧义、缺参和手册外问题。
每种决策器独立统计。至少保留一条失败案例和修正前后的轨迹。

| 记录项 | 计算方式 |
| --- | --- |
| 路由准确率 | 技能选择正确的题数 / 所有标注题数 |
| 工具误调用率 | 不应调用却执行的题数 / 不应调用的题数 |
| 任务成功率 | 满足完整业务验收要求的题数 / 总题数 |
| 响应耗时 | 固定设备与模型，记录请求数及 P50、P95 |

分母为零时记录不适用。说明哪些规则在调用模型之前已确定，
哪些步骤真正依赖模型。模型决策质量应在实际进入决策器的样本上另行分析。
