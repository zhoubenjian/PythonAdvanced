# Week 08 · PyTorch 训练循环与手写数字识别

[总路线](../docs/java-ai-weekly-roadmap.md) · [知识点](knowledge-notes.md)
· [面试问答](interview-questions.md)

## 本周交付

从 Week 02 的梯度下降过渡到自动求导，独立实现十分类训练和验证。
建议在 `week08/train_digits.py` 实现，实验记录写到本周的 `review.md`。

## 实现顺序

1. 用 `load_digits(return_X_y=True)` 获取 8×8 灰度图。
   按下面代码拆分行号，保存给 Week 09 复用。像素转 float32 后除以固定上限 16，
   标签转 long。
2. 先用逻辑回归跑验证基线。再写 `Linear(64,32) → ReLU → Linear(32,10)`，
   最后一层输出 logits。固定随机种子，批量 64，先用 Adam 和 0.001 学习率。
3. 单批次依次做梯度清零、前向、交叉熵、反向和更新。
   先试着让模型记住 32 张图，再跑全量训练，逐轮记录训练损失与验证 macro-F1。
4. 将验证集最佳权重立即写入文件或深拷贝。记录网络定义、缩放规则、种子和类别顺序。
   测试集留给下周最终评估。

## 固定拆分，便于跨周对照

```python
import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

X, y = load_digits(return_X_y=True)
train, rest = train_test_split(
    np.arange(len(y)), test_size=0.4, stratify=y, random_state=42
)
val, test = train_test_split(
    rest, test_size=0.5, stratify=y[rest], random_state=42
)
```

`load_digits` 随 scikit-learn 安装。直接保存三个索引数组即可复用原始像素。

## 自测清单

- [ ] 共 1797 张图，训练、验证和测试分别是 1078、359、360。
  三组行号互斥且覆盖全部样本。
- [ ] 一批 B 张图的 logits 形状为 `(B,10)`，标签为 `(B,)`。
  十类全零 logits 的单样本损失约为 2.3026。
- [ ] 验证和加载权重后使用相同模式，对固定样本预测一致。
  模型表现用验证基线对照。

## 离线练习与排错

缺 PyTorch 时先用 sklearn 逻辑回归建立十分类基线，
用 NumPy 实现稳定 softmax 和单批交叉熵。记录尚待验证的反向传播和权重恢复。

复盘时写下输入、实际输出和一个需要解释的差异。

[复盘模板](../docs/weekly-review-template.md)
[上一周](../week07/README.md) · [下一周](../week09/README.md)
