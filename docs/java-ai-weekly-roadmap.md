# Java + AI 工程自学路线

面向有 Java 后端经验的工程师。沿用 Week 01–03 的模型评估经验，
把现有 .NET/C# 手册 RAG 做成可评估、可通过 Java 调用、可离线演示的应用。
2027 年 3 月用可复现的实验和演示复盘求职进展。

## 从哪里开始

当前 `rag_demo/build_index.py` 已能解析 PDF、保留原始页码、清洗、重叠切块，
并在进程内完成 TF-IDF 向量化。索引持久化和独立检索是下一步。
现有正文键为 `chunk`，块 ID 形如 `p0004_01`。
此前同一份 PDF 的本机基准为 1346 个有文本的页面和 3448 个块。
更换依赖版本后如有差异，记录原因并重新核对页码和块长度。

**现在先做 Week 04 的任务 1 和 2。**
在两个独立进程里分别构建、加载索引，再用预先核对过页码的问题跑一次 Top-K。

- [当前 RAG 开发指南](../rag_demo/development-guide.md)
- [Week 03 实验复盘](../week03/README.md)
- [Java + AI 求职手册](ai-career-interview-guide.md)

## Week 04–15

从 2026 年 12 月 21 日起按周推进，3 月 8–14 日做项目和面试复盘。
建议每周安排 5–8 小时，其中一次写最小实现，一次验证和复盘，
再留 20 分钟口述面试题。现场工作较忙时，优先完成最小交付，可选练习顺延。
下面每周都有任务提纲、知识点和一题一答的参考答案。

| 周次 | 最小交付 | 任务 | 知识点 | 面试 |
| --- | --- | --- | --- | --- |
| 04 | 索引落盘，命令行检索 | [任务](../week04/README.md) | [笔记](../week04/knowledge-notes.md) | [问答](../week04/interview-questions.md) |
| 05 | 双路检索、RRF 和检索评估 | [任务](../week05/README.md) | [笔记](../week05/knowledge-notes.md) | [问答](../week05/interview-questions.md) |
| 06 | 本地问答、引用和拒答 | [任务](../week06/README.md) | [笔记](../week06/knowledge-notes.md) | [问答](../week06/interview-questions.md) |
| 07 | Python 问答 HTTP 接口 | [任务](../week07/README.md) | [笔记](../week07/knowledge-notes.md) | [问答](../week07/interview-questions.md) |
| 08 | Spring Boot 调用 Python | [任务](../week08/README.md) | [笔记](../week08/knowledge-notes.md) | [问答](../week08/interview-questions.md) |
| 09 | 超时、并发控制和排障 | [任务](../week09/README.md) | [笔记](../week09/knowledge-notes.md) | [问答](../week09/interview-questions.md) |
| 10 | 索引版本、切换和回滚 | [任务](../week10/README.md) | [笔记](../week10/knowledge-notes.md) | [问答](../week10/interview-questions.md) |
| 11 | 多文档、授权和引用隔离 | [任务](../week11/README.md) | [笔记](../week11/knowledge-notes.md) | [问答](../week11/interview-questions.md) |
| 12 | 稀疏与稠密检索对照 | [任务](../week12/README.md) | [笔记](../week12/knowledge-notes.md) | [问答](../week12/interview-questions.md) |
| 13 | 端到端回归评估 | [任务](../week13/README.md) | [笔记](../week13/knowledge-notes.md) | [问答](../week13/interview-questions.md) |
| 14 | 无外网部署与故障演示 | [任务](../week14/README.md) | [笔记](../week14/knowledge-notes.md) | [问答](../week14/interview-questions.md) |
| 15 | 项目讲解、简历和模拟面试 | [任务](../week15/README.md) | [笔记](../week15/knowledge-notes.md) | [问答](../week15/interview-questions.md) |

## 到现场前的离线准备

- 带上经允许使用的 PythonAdvanced 工作副本、公开 PDF、项目笔记和合成测试样例。
  在现场使用合成数据练习鉴权和多租户。项目材料对外展示前，以现场的数据规则为准。
- 在可联网且与现场匹配的 Linux 环境准备 Python 依赖。记录 CPU 架构、Python
  主次版本和实跑通过的包版本，尤其是 PyMuPDF、scikit-learn、NumPy 和 SciPy。
  FastAPI 阶段还需准备 FastAPI、Uvicorn、pytest、httpx。
  在干净的虚拟环境验证安装；依赖缺失时优先使用现场已有的包或内部源。
- 如果允许转入离线包，在准备机用
  `python -m pip download -r requirements-lock.txt -d wheelhouse` 下载。
  该锁定文件由你在验证过的项目环境中准备，检查所有直接和间接依赖都包含在内。
  在现场激活新建的虚拟环境后，用
  `python -m pip install --no-index --find-links=wheelhouse -r requirements-lock.txt` 验收。
- Java 优先沿用熟悉的 JDK 和 Spring Boot 版本。选择 Spring Boot 3 时使用
  Java 17 或更高。在同一套 JDK/Maven 配置下先联网跑练习工程的 `mvn verify`，
  再用同一本地仓库跑 `mvn -o verify`，确认插件、测试依赖和传递依赖齐全。
  这里的源码工程和依赖需在现场允许的范围内准备。
- 默认用本地片段回答器、公开 PDF 和回环地址联调。
  若缺 PDF 解析库，先用文档中给出的合成文本练后续逻辑。
  若缺 Web 框架，先练固定 JSON 契约和 JDK HttpClient，补齐后再做双进程联调。
  若现场已有获准使用的本地生成服务，Week 06 可以换用真实生成器，
  沿用相同的输入、引用校验与验收用例。
  Week 12 如无可用 embedding 模型，使用固定的小向量练评分与评估，
  并把真实语义检索实验标为待验证。

## 每周如何独立校核

1. 先读任务和验收，再在纸上写出函数的输入、输出和两个边界条件。
2. 先用可手算的小样例，再用真实 PDF 或双进程复跑。
   报错时记下命令、输入、实际输出和预期输出，一次只改一个因素。
3. 按 [周复盘模板](weekly-review-template.md) 填入自己的结果。
   参考答案用来对照。面试时用本周实际取得的证据作答。

练习代码集中在 `rag_demo/` 和计划中的 `java_ai_gateway/`。
每个 Week 目录是当周任务和复习入口，便于累计笔记。
