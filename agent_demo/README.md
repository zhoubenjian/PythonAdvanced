# Agent 与 Skills 实战 · Java 后端转型练习

[返回项目](../README.md) · [动手任务](exercises.md)
· [知识点](knowledge-notes.md) · [面试问答](interview-questions.md)

用一个只读助手练习两种请求。订单查询沿用 [Week 12](../week12/README.md)
的合成样本，手册问答调用已有的 [RAG](../rag_demo/generation/ask.py)。
练习目标是能解释每次选了哪个技能、谁允许工具执行、失败时如何退出。

## 先跑三条命令

从仓库根目录运行。建议沿用 Python 3.12 环境。
如果缺依赖，执行 `python -m pip install -r agent_demo/requirements.txt`。
离线时可提前准备 PyYAML 和 pytest 的安装包。默认不访问模型或外网。

```bash
python -m agent_demo --list
python -m agent_demo "订单 ORD-0042 到哪了？"
python -m agent_demo "订单 ORD-0043 到哪了？"
```

CLI 固定以模拟用户 U1 运行。第一笔订单属于 U1，状态为运输中，
`trace` 应有一次 `lookup_order`。另一笔属于 U2，返回 `unavailable`，
`trace` 应为空。比较两次请求，在 [agent.py](agent.py) 找到分支。

**第一练**　运行 `python -m agent_demo "我的包裹到哪了？"`。
当前会得到 `no_skill`。按[动手任务](exercises.md)让系统识别为订单咨询，
询问订单号，同时保持工具调用次数为零。

## 看懂一次运行

```text
用户问题 + 可信调用方传入的 user_id
    ↓
读取技能目录 → 无候选或多候选时澄清
    ↓
检查订单号、归属和只读范围
    ↓
决策器提出动作 ← 上一次工具的返回状态
    ↓                    ↑
检查工具名与参数 → 调用一次只读工具
    ↓
finish 时返回工具原文与引用，异常时返回停止原因
```

| 文件 | 从哪里开始看 |
| --- | --- |
| [catalog.py](catalog.py) | 发现 SKILL.md、读取元数据、匹配候选 |
| [订单技能](skills/order-status/SKILL.md) | 问题含订单号时如何处理歧义 |
| [手册技能](skills/csharp-manual/SKILL.md) | 保留原文、引用以及拒答 |
| [planner.py](planner.py) | 规则与本机模型共用一个决策接口 |
| [agent.py](agent.py) | 动作校验、观察结果、重复保护、步数上限 |
| [tools.py](tools.py) | 订单归属检查与原项目问答适配 |
| [test_agent.py](tests/test_agent.py) | 用 pytest 和 Mock 验证异常分支 |
| [cases.jsonl](cases.jsonl) | 记录预期技能、业务状态和调用顺序 |

`skills/` 下是项目内的教学样例，未安装为全局 Codex 技能。
两份文件均使用 YAML 头与 Markdown 正文。
本项目用自定义的 `metadata.keywords` 做关键词匹配。
默认规则版只读元数据，运行逻辑由 Python 实现。
可选模型版只接收已选中技能的正文。修改正文不会自动改变 Python 规则。

## 复跑测试与评估

```bash
python -m pytest agent_demo/tests -q
python -m agent_demo.evaluate
```

手册工具复用原来的 Python 环境与本地索引。
首次使用或换电脑时按 [RAG 开发指南](../rag_demo/development-guide.md)准备。
索引只从自己构建的可信文件加载。

```bash
python -m agent_demo "什么是装箱与拆箱？"
python -m agent_demo.evaluate --with-rag
```

| 规则版基线 | 通过数 | 不应调用工具时的误调用数 |
| --- | --- | --- |
| 仅合成数据 | 8 / 8 | 0 / 6 |
| 加入两条手册问题 | 10 / 10 | 0 / 6 |

这些是固定教学样本的回归结果。编号 09 验证引用第 1038 页。
编号 10 刻意记录当前抽取器只支持固定问题的限制。
它的通过表示复现了预期拒答，不能据此认定手册中没有答案。
后续提升回答能力时，应复核原文并更新题目的验收目标。

## 可选练习 · 本机 Ollama 决策

有已安装并运行的 Ollama 时，先用 `ollama list` 找到本机可用模型。
把下方的 MODEL_NAME 替换成实际名称。只用公开或合成问题练习。

```bash
python -m agent_demo --model MODEL_NAME "订单 ORD-0042 到哪了？"
python -m agent_demo.evaluate --model MODEL_NAME
```

适配器请求本机 `127.0.0.1:11434/api/generate`，使用 JSON 格式。
模型只能提出动作。选择技能、授权、参数校验和最终引用由程序负责。
当前没有让模型直接撰写答案。不可用时返回 `planner_error`，
不会静默改用规则。单元测试模拟了 HTTP 响应，实机结果请单独记录。

## 学习顺序

1. 练技能选择和歧义处理，完成一个可复现的失败案例。
2. 亲手增加第三个 Skill 和工具，写正常、拒答、故障三类测试。
3. 比较规则、模拟决策与真实模型，记录参数错误和多余调用。
4. 加入多轮澄清、会话隔离、MCP 对照实验，再用 Spring Boot 联调。
5. 用[面试问答](interview-questions.md)复述一条链路和一条错误路径。
   在[周复盘](../docs/weekly-review-template.md)中分别记录已实现与计划内容。
