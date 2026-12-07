"""Week 03 真实数据模型评估练习。"""


def main() -> None:
    """完成数据拆分与标准化。

    1. 加载 load_breast_cancer()，将恶性样本映射为正类 1。
    2. 以随机种子 42 分层拆出 60% 训练集、20% 验证集、20% 测试集。
    3. 只用训练集拟合 StandardScaler，再用同一个 scaler 转换三份数据。
    4. 打印各集合的样本数和类别计数，以及标准化后训练集前 3 列的均值和标准差。
    """
    raise NotImplementedError("实现 Week 03 的数据拆分与标准化")


if __name__ == "__main__":
    main()
