# Java + AI 工程实践 · Week 04–15

从 [Week 03 的评估实验](../week03/README.md) 接着练习。
最终准备两份有实测数据的作品，一份接口风险分析报告，
一套 Java 调用 Python 分类服务的工单分派演示。
数字识别和注意力实验用来解释模型的训练过程。

## 从今天开始

先打开 [Week 04](../week04/README.md)，新建 `week04/baseline.py`。
用文档中的生成器复现训练和验证标签分布，再比较两个基线。
本计划给出任务与自测标准。各周文档里的建议文件名是你要实现的练习入口。

- 每周约 5–8 小时。先用一个小样例手算，再完成脚本和一组失败用例。
- 时间紧时，先做每周第一项任务和第一条自测，记下恢复练习时要运行的命令。
- 周末用 [复盘模板](weekly-review-template.md) 记录版本、数据、结果与局限。
  先口述本周四道面试题，再逐题核对参考答案。
- 入职面试可结合 [求职手册](ai-career-interview-guide.md) 和
  [基础知识清单](interview-roadmap.md) 复习。履历只写实际跑过的实验。

## 12 周安排

建议从 2026 年 12 月 21 日开始，2027 年 3 月 14 日完成阶段复盘。
每个任务页都能打开本周的知识点和一题一答。

### 数据与决策

- [Week 04 · 特征工程与接口超时预测](../week04/README.md)（12/21–12/27）
  用请求到达时可见的信息，预测最终耗时是否超过 280 毫秒。
- [Week 05 · 决策树、随机森林与梯度提升](../week05/README.md)（12/28–01/03）
  用相同输入比较模型能否学到队列深度和写请求的交互。
- [Week 06 · 概率校准与告警阈值](../week06/README.md)（01/04–01/10）
  把超时概率变成一个能解释代价的告警决策，完成第一份可复现实验报告。
- [Week 07 · 无监督异常检测与告警预算](../week07/README.md)（01/11–01/17）
  用调用指标找异常时间窗，比较固定阈值和 Isolation Forest。

### 图像分类

- [Week 08 · PyTorch 训练循环与手写数字识别](../week08/README.md)（01/18–01/24）
  从 Week 02 的梯度下降过渡到自动求导，独立实现十分类训练和验证。
- [Week 09 · 卷积网络与泛化实验](../week09/README.md)（01/25–01/31）
  在同一份数字数据上比较 MLP 和 CNN，定位模型最易混淆的数字。

### 文本与 Transformer

- [Week 10 · 中文工单分类与数据泄漏](../week10/README.md)（02/01–02/07）
  训练一个离线可用的工单分类器，为后续 Java 服务提供可复现模型。
- [Week 11 · 自注意力与 Transformer 编码器](../week11/README.md)（02/08–02/14）
  手算注意力，复现 padding 掩码，再试一个小型工单编码器。
- [Week 12 · 大模型结构化输出与工具调用](../week12/README.md)（02/15–02/21）
  把一段中文工单转成可校验的业务字段，并完成一次受控的只读工具调用。

### 模型服务与 Java 应用

- [Week 13 · FastAPI 模型服务与推理一致性](../week13/README.md)（02/22–02/28）
  把 Week 10 的工单分类 Pipeline 交付为可由 Java 调用的 HTTP 服务。
- [Week 14 · Spring Boot 智能派单与服务可靠性](../week14/README.md)（03/01–03/07）
  用 Java 实现业务决策，接入 Python 分类结果，验证模型不可用时工单仍能进入人工队列。
- [Week 15 · 数据漂移、版本回滚与项目复盘](../week15/README.md)（03/08–03/14）
  用两批可重复的请求检验分布变化，完成一次模型发布演练和 Java + AI 面试演示。

## 三条可以单独开始的练习

- **接口分析**从 Week 04 开始。Week 04–06 共用一份数据和切分，
  Week 07 可单独跑合成指标异常检测。评估时同时记录命中、漏报与成本。
- **数字识别**从 Week 08 开始。Week 09 沿用相同的样本下标。
  只有深度学习部分需要 PyTorch，CPU 即可跑小规模实验。
- **智能派单**从 Week 10 开始。Week 13 直接复用 Week 10 的模型。
  Week 11 和 12 分别做编码器实验和结构化输出实验，均可独立补做。
  Week 14 接 Java，Week 15 用同一条请求演示版本切换和故障恢复。

## 内网环境准备

### Python

使用目标 Linux 的 Python 版本和 CPU 架构准备依赖。
NumPy、scikit-learn 和随包提供的 digits 数据足以启动前半程。
深度学习准备 CPU 版 PyTorch。服务联调另需 FastAPI、Uvicorn、httpx 和 pytest。
样本生成、模型训练和接口联调都可在本机进行。

先在相同平台的干净虚拟环境安装并跑通所需版本。
把依赖清单和适配目标平台的 wheel 包保存到可带入的目录。
检查 `requirements-lock.txt` 中是否含本机绝对路径、未缓存的外部地址或额外索引。
使用专用 PyTorch 包源时也要保存对应 wheel。

```bash
# 准备机，已激活验证过的虚拟环境
python -m pip freeze > requirements-lock.txt
python -m pip wheel -r requirements-lock.txt -w wheelhouse

# 离线验收，在目标机器或同构环境中操作
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --no-index --find-links=wheelhouse -r requirements-lock.txt
python -m pip check
python -c "from sklearn.datasets import load_digits; print(load_digits().data.shape)"
```

最后一行应显示 `(1797, 64)`。缺 PyTorch 时先完成 Week 08、09、11
中的 NumPy 和 sklearn 对照。缺本地大模型时用 Week 12 的固定响应测工具路由，
单独标注真实模型效果待测。

### Java

提前准备 JDK 17、Maven 和 Spring Boot 3 工程依赖。
在有 `pom.xml` 的练习工程目录先执行 `mvn verify`，再用同一仓库执行
`mvn -o verify`。离线构建也需要插件和传递依赖。
如果只有 JDK，先用 record、假客户端和内存队列验证分派与去重，
再用 `java.net.http.HttpClient` 接入本机 Python。

## 3 月自测

1. 用一张图讲清请求字段、训练输入、概率输出和派单决策。
2. 从头跑一个模型，解释一次数据泄漏、一次失败实验和一项指标的分母。
3. 用两条请求演示自动派单与转人工，模拟下游故障，定位并恢复。
4. 用 90 秒介绍自己的 Java 经验和 AI 作品，说明哪些能力已有运行记录支持。
