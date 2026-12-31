# RAG 专题 · C# 手册问答与 Java 接入

面向有 Java 后端经验的工程师。沿用 Week 01–03 的模型评估经验，
把现有 .NET/C# 手册 RAG 做成可评估、可通过 Java 调用、可离线演示的应用。
2027 年 3 月用可复现的实验和演示复盘求职进展。

## 从哪里开始

当前已完成 PDF 解析、清洗、重叠切块和 TF-IDF 索引落盘。
[检索模块](retrieval/retrieval.py) 可以在独立进程加载 `rag_demo/data/index.pkl`，
按命令行传入的问题返回块 ID、页码、相似度和正文预览。
现有正文键为 `chunk`，块 ID 形如 `p0004_01`。
此前同一份 PDF 的本机基准为 1346 个有文本的页面和 3448 个块。
更换依赖版本后如有差异，记录原因并重新核对页码和块长度。

专题 01 已跑通，复现命令和实测结果见 [TF-IDF 检索](step01/README.md)。
[专题 02](step02/README.md) 已完成双路检索、RRF 融合和术语归一化。
[检索复盘](step02/retrieval-review.md) 记录了三轮对照结果。
[专题 03](step03/README.md) 已跑通固定问题的本地抽取、引用回填和拒答。
已支持传入自定义回答器。可跟着[问答流程与实测记录](step03/ask-flow.md)复现，
再用含指令文字的片段测试引用规则。

- [Java + AI · 12 个 GitHub 项目与实战练习](github-projects.md)
- [当前 RAG 开发指南](development-guide.md)
- [Week 03 实验复盘](../week03/README.md)
- [Java + AI 求职手册](../docs/ai-career-interview-guide.md)
- [PDF 页码面试题](interview-questions.md)
- [Java 手册项目的求职材料与专项问答](career-interview.md)

## 12 个专题

原 Week 04–15 的练习按原顺序保存在这里。专题 01 对应原 Week 04。
各专题可独立于主线按需推进，命令均从仓库根目录运行。

- [专题 01 · 索引落盘，命令行检索](step01/README.md)
  [笔记](step01/knowledge-notes.md) · [问答](step01/interview-questions.md)
- [专题 02 · 双路检索、RRF 和检索评估](step02/README.md)
  [笔记](step02/knowledge-notes.md) · [问答](step02/interview-questions.md)
- [专题 03 · 本地问答、引用和拒答](step03/README.md)
  [笔记](step03/knowledge-notes.md) · [问答](step03/interview-questions.md)
- [专题 04 · Python 问答 HTTP 接口](step04/README.md)
  [笔记](step04/knowledge-notes.md) · [问答](step04/interview-questions.md)
- [专题 05 · Spring Boot 调用 Python](step05/README.md)
  [笔记](step05/knowledge-notes.md) · [问答](step05/interview-questions.md)
- [专题 06 · 超时、并发控制和排障](step06/README.md)
  [笔记](step06/knowledge-notes.md) · [问答](step06/interview-questions.md)
- [专题 07 · 索引版本、切换和回滚](step07/README.md)
  [笔记](step07/knowledge-notes.md) · [问答](step07/interview-questions.md)
- [专题 08 · 多文档、授权和引用隔离](step08/README.md)
  [笔记](step08/knowledge-notes.md) · [问答](step08/interview-questions.md)
- [专题 09 · 稀疏与稠密检索对照](step09/README.md)
  [笔记](step09/knowledge-notes.md) · [问答](step09/interview-questions.md)
- [专题 10 · 端到端回归评估](step10/README.md)
  [笔记](step10/knowledge-notes.md) · [问答](step10/interview-questions.md)
- [专题 11 · 无外网部署与故障演示](step11/README.md)
  [笔记](step11/knowledge-notes.md) · [问答](step11/interview-questions.md)
- [专题 12 · 项目讲解、简历和模拟面试](step12/README.md)
  [笔记](step12/knowledge-notes.md) · [问答](step12/interview-questions.md)

## 代码目录与运行命令

专题目录 `step01/` 到 `step12/` 保留学习任务、笔记和复盘。代码按功能组织。
以下命令在仓库根目录运行。切换设备后先按[开发指南](development-guide.md)准备环境。

| 目录 | 主要内容 |
| --- | --- |
| `indexing/` | [解析手册、切块和构建索引](indexing/build_index.py) |
| `retrieval/` | [TF-IDF、关键词和 RRF](retrieval/retrieval.py) |
| `evaluation/` | 题集、批量评测和单题分析，详见[专题 02](step02/README.md) |
| `tests/` | 测试目录，个人复习脚本仅在本地保留 |
| `generation/` | [本地问答、引用校验与拒答](generation/ask.py) |
| `api/` | 为专题 04 的服务接口预留 |

```bash
# 新环境首次运行或手册、切块规则发生变化时构建索引
python -m rag_demo.indexing.build_index

# 使用本地索引
python -m rag_demo.retrieval "LINQ 的延迟执行是什么意思？"
python -m rag_demo.evaluation.evaluate_retrieval
python -m rag_demo.evaluation.analyze_retrieval
python -m rag_demo.generation.ask
```

[公共路径](paths.py) 统一定位手册、索引和题集。
检索包通过 [`__init__.py`](retrieval/__init__.py) 导出常用函数，
通过 [`__main__.py`](retrieval/__main__.py) 提供命令行入口。

```python
from rag_demo.paths import INDEX_PATH
from rag_demo.retrieval import load_index, search_tfidf

index = load_index(INDEX_PATH)
hits = search_tfidf("LINQ", index, top_k=5)
```

在 PyCharm 中选择 **Module name**，填入上面命令中 `-m` 后的模块名，
例如 `rag_demo.retrieval`。工作目录选仓库根目录，查询放在 **Parameters** 中。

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
  若现场已有获准使用的本地生成服务，专题 03 可以换用真实生成器，
  沿用相同的输入、引用校验与验收用例。
  专题 09 如无可用 embedding 模型，使用固定的小向量练评分与评估，
  并把真实语义检索实验标为待验证。

## 每个专题如何独立校核

1. 先读任务和验收，再在纸上写出函数的输入、输出和两个边界条件。
2. 先用可手算的小样例，再用真实 PDF 或双进程复跑。
   报错时记下命令、输入、实际输出和预期输出，一次只改一个因素。
3. 按 [周复盘模板](../docs/weekly-review-template.md) 填入自己的结果。
   参考答案用来对照。面试时用本周实际取得的证据作答。

练习代码集中在 `rag_demo/` 和计划中的 `rag_demo/java_ai_gateway/`。
各专题目录是任务和复习入口，便于累计笔记。
