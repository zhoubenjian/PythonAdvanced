# PythonAdvanced · Java + AI 工程实践

从 NumPy 手写回归模型，到基于手册的检索问答和只读工具调用。
按周组织的模块同时包含已实现的实验和后续开发计划。

## 学习入口

- [Ubuntu 上检查 Codex CLI 与本地模型](docs/ubuntu-codex-setup.md)
- [Week 01 · 线性回归](week01/README.md)
- [Week 02 · 逻辑回归与二分类指标](week02/faq.md)
- [Week 03 · 交叉验证与错例分析](week03/README.md)
- [Week 04–15 · 工程实践路线与离线环境](docs/java-ai-weekly-roadmap.md)
- [周复盘模板](docs/weekly-review-template.md) · [工程实践指南](docs/ai-engineering-guide.md)
- [独立专题 · RAG Demo](rag_demo/README.md)
- [独立专题 · Agent 与 Skills 实战](agent_demo/README.md)
- [Java + AI · 12 个 GitHub 项目与实战练习](rag_demo/github-projects.md)

## 从哪里开始

- 想验证梯度与模型指标，可以从 Week 01–03 的实现和实验记录开始。
- 想了解文档检索，可以跟着 [RAG 示例](rag_demo/README.md)核对原始页码。
- 想观察工具调用，运行 `python -m agent_demo "订单 ORD-0042 到哪了？"`。
  默认使用合成订单和本地规则，依赖见 [Agent 指南](agent_demo/README.md)。

## 2026 年 12 月至 2027 年 3 月

- **Week 04–07** 用合成服务指标训练超时分类器，比较树模型、校准与异常检测。
- **Week 08–09** 在 CPU 上练习 PyTorch 训练循环、卷积和十分类错例分析。
- **Week 10–12** 做中文工单分类，手算注意力，练习结构化输出和只读工具调用。
- **Week 13–15** 用 FastAPI 和 Spring Boot 实现智能派单，演练降级、监控与回滚。

各周目录列出开发任务、数据样例、自测清单和技术说明。
后续实验可从 [Week 04 的数据生成器](week04/README.md)开始。

## 实验目标与验收

1. **业务预测服务**。记录字段定义、正负样本比例、模型对比、校准与阈值选择。
   用误报或漏报说明不同决策的代价。
2. **图像分类**。保留网络结构、训练配置、最佳模型、混淆矩阵和典型错例。
   在相同划分上对照迁移学习效果。
3. **中文工单分派**。跟踪一条请求经过文本分类、Java 业务规则和队列的过程。
   验证模型不可用时是否能转入人工处理，并记录回滚结果。

实验报告应包含可复现的命令、运行条件、指标分母、失败案例与已知局限。
用[周复盘模板](docs/weekly-review-template.md)记录改动前后的差异。

## Markdown 排版约定

正文尽量在句末或分句处换行，建议每行约 88 个显示列，中文宽字符按两列计。
列表续行对齐正文。行内代码、链接、表格和命令按语法保留完整。
