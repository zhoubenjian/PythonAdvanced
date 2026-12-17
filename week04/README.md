# Week 04 · 特征工程与接口超时预测

[总路线](../docs/java-ai-weekly-roadmap.md) · [知识点](knowledge-notes.md)
· [面试问答](interview-questions.md)

## 本周交付

用请求到达时可见的信息，预测最终耗时是否超过 280 毫秒。
建议在 `week04/baseline.py` 实现，实验记录写到本周的 `review.md`。

## 实现顺序

1. 把下列生成器写进本周脚本，打印字段范围和正例比例。
   行号模拟到达顺序。每一行代表一次请求，数据仅用于练习。
2. 按原顺序取前 1800 条训练、中间 600 条验证、最后 600 条测试。
   保留三段行号，后两周复用这次切分。
3. 先做永远预测正常的基线，
   再用 `StandardScaler` 与 `LogisticRegression` 组成 Pipeline。
   只对训练段调用 `fit`，在验证段以 0.50 判类。
4. 挑一个漏报，写出请求到达时能读取的字段。试着解释为什么响应码、
   耗时与请求结束时间会让离线分数虚高。

## 可直接复现的数据生成器

同一个种子配合同一调用顺序才能复现样本。把生成逻辑封装成函数，
供 Week 05、06 导入。将 `latency` 留作核对，特征矩阵只放前三列。

```python
import numpy as np

rng = np.random.default_rng(42)
n = 3000
queue = rng.integers(0, 101, n)
size = rng.integers(1, 257, n)  # 请求体大小，单位为 KiB
write = rng.integers(0, 2, n)  # 1 表示写请求
extra = 90 * ((queue > 75) & (write == 1))
latency = 30 + 1.7 * queue + 0.3 * size + 35 * write + extra
latency = latency + rng.normal(0, 35, n)
X = np.column_stack((queue, size, write))
y = (latency > 280).astype(int)
```

用 `X[:1800]`、`X[1800:2400]`、`X[2400:]` 分段，标签使用相同下标。
可以从 [Week 03 五折实验](../week03/model_evaluation/cross_validate_model.py)
复习 Pipeline 的拟合与预测。

## 自测清单

- [ ] 训练特征形状为 `(1800, 3)`。按给定生成器，训练段有 242 个正例，验证段有 73 个。
- [ ] 全判正常在验证段产生 73 个 FN，正类 Recall 为 0。
  模型报告按同一正类口径计算。
- [ ] 保存切分范围、生成器种子、两组混淆矩阵和验证集 Average Precision，
  留出测试集到 Week 06。

## 离线练习与排错

离线用 NumPy 和 scikit-learn。缺 pandas 时用数组即可。
若正例数对不上，先检查随机数调用顺序和 `>` 的边界。

<details>
<summary>跑完再看 · 逻辑回归参考结果</summary>

本地用默认逻辑回归、训练段标准化和 0.50 阈值，验证集混淆矩阵为
`[[521, 6], [16, 57]]`。行表示真实类别，列表示预测类别，顺序均为 0、1。
先验算第二行之和是 73，再算出 Recall 为 `57 / 73 ≈ 0.7808`。
若结果不同，检查正类概率列、切分顺序和预处理拟合范围。

</details>

复盘时写下输入、实际输出和一个需要解释的差异。

[复盘模板](../docs/weekly-review-template.md) · [下一周](../week05/README.md)
