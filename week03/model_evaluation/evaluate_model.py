"""Week 03 真实数据模型评估练习。"""
import numpy as np
import pandas as pd

from numpy.typing import NDArray
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, recall_score, precision_score, f1_score, confusion_matrix

from week02.logistic_regression.from_scratch import fit, predict, predict_proba
from week02.logistic_regression.metrics import manual_confusion_matrix


def main() -> None:
    """完成数据拆分与标准化。

    1. 加载 load_breast_cancer()，将恶性样本映射为正类 1。
    2. 以随机种子 42 分层拆出 60% 训练集、20% 验证集、20% 测试集。
    3. 只用训练集拟合 StandardScaler，再用同一个 scaler 转换三份数据。
    4. 打印各集合的样本数和类别计数，以及标准化后训练集前 3 列的均值和标准差。
    """
    # 1-1. 加载包含良性和恶性样本的乳腺癌数据集。
    bc_data = load_breast_cancer()

    # 1-2. sklearn 原始标签是 0=恶性、1=良性。
    # 比较 target == 0 得到布尔数组，转成整数后就是 1=恶性、0=良性。
    # 这样 Recall 衡量恶性样本的检出比例，FN 统计被误判为良性的恶性样本。
    bc_data.target = (bc_data.target == 0).astype(int)
    X = bc_data.data
    y = bc_data.target

    # 2-1. 固定随机种子，按标签分层拆出约 60% 训练集和 40% 临时集。
    X_train, X_temp, y_train, y_temp = train_test_split(
        X,
        y,
        train_size=0.6,
        stratify=y,
        random_state=42,
    )

    # 2-2. 对临时集再次按标签分层，平分为验证集和测试集。
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp,
        y_temp,
        test_size=0.5,
        stratify=y_temp,
        random_state=42,
    )

    # 3-1. 仅用训练集估计各列的均值和标准差，防止预处理泄漏验证集和测试集的信息。
    scaler = StandardScaler()
    scaler.fit(X_train)

    # 3-2. 三份数据共享训练集的标准化参数，确保模型看到相同尺度的特征。
    X_train_scaled = scaler.transform(X_train)
    X_val_scaled = scaler.transform(X_val)
    X_test_scaled = scaler.transform(X_test)

    # 4-1. 打印各集合的样本数和类别计数
    def count_positive_negative(y):
        """按 (良性数, 恶性数) 返回。若某类缺失，对应计数为 0。"""
        vc = pd.Series(y).value_counts().to_dict()
        return vc.get(0, 0), vc.get(1, 0)

    train_neg, train_pos = count_positive_negative(y_train)
    val_neg, val_pos = count_positive_negative(y_val)
    test_neg, test_pos = count_positive_negative(y_test)

    summary = pd.DataFrame(
        {
            "样本总数": [len(y_train), len(y_val), len(y_test)],
            "良性（0）": [train_neg, val_neg, test_neg],
            "恶性（1）": [train_pos, val_pos, test_pos],
        },
        index=["训练集", "验证集", "测试集"],
    )
    print(summary)

    print("-" * 66)

    # 4-2. 打印标准化后训练集前 3 列的均值和标准差
    print(f"标准化后训练集前 3 列的均值: {X_train_scaled[:, :3].mean(axis=0)}")
    print(f"标准化后训练集前 3 列的标准差: {X_train_scaled[:, :3].std(axis=0)}")


    print("\n" + "=" * 88 + "\n")


    # 5-1. 两个模型使用相同的标准化训练集和验证集，便于比较指标。
    # 手写 predict 默认将恶性概率 >= 0.5 的样本判为正类。
    weights, intercept, losses = fit(X_train_scaled, y_train)
    y_pred = predict(X_val_scaled, weights, intercept)
    manual_confusion_matrix(y_val, y_pred)

    print("-" * 66)

    # 5-2. sklearn 默认使用 L2 正则化，手写模型未添加正则项。
    lr = LogisticRegression()
    lr.fit(X_train_scaled, y_train)
    # 概率列按 classes_ 排列，此处第二列对应恶性标签 1。
    # 两个模型统一使用 >= 0.5，确保概率恰好等于阈值时判定一致。
    y_pred = (lr.predict_proba(X_val_scaled)[:, 1] >= 0.5).astype(int)
    print(f"accuracy(准确率): {accuracy_score(y_val, y_pred):.4f}")
    print(f"precision(精确率): {precision_score(y_val, y_pred):.4f}")
    print(f"recall(召回率): {recall_score(y_val, y_pred):.4f}")
    print(f"f1_score：(调和平均值): {f1_score(y_val, y_pred):.4f}")


    print("\n" + "=" * 88 + "\n")


    # 6-0. 不同阈值对比
    thresholds = [0.2, 0.3, 0.4, 0.5]

    # 6-1. 自定义模型 每档阈值复用同一组验证集概率，便于单独观察阈值对漏报和误报的影响。
    rows1 = []
    y_prob = predict_proba(X_val_scaled, weights, intercept)

    for threshold in thresholds:
        y_pred = (y_prob >= threshold).astype(int)
        (_, fp, fn, _), (_, _, recall, f1) = manual_confusion_matrix(
            y_val,
            y_pred,
            verbose=False
        )
        rows1.append({
            "Threshold": threshold,
            "FN": fn,
            "FP": fp,
            "Recall": recall,
            "F1": f1,
        })

    print("自定义模型 最佳阈值:")
    summary = pd.DataFrame(rows1)
    # 先在验证集上保留最多漏报 2 个的候选。
    eligible = summary[summary["FN"] <= 2]
    if eligible.empty:
        manual_best_threshold = None
        print("自定义模型 没有符合要求的阈值")
    else:
        # 优先减少误报（FP），误报相同时再选漏报（FN）更少的一档。
        selected = eligible.sort_values(by=["FP", "FN"]).head(1)
        # 小数位只在打印时格式化，表中的指标仍可按数值比较。
        print(selected.to_string(
            index=False,
            justify="right",
            formatters={
                "Threshold": "{:.2f}".format,
                "Recall": "{:.4f}".format,
                "F1": "{:.4f}".format,
            },
        ))

        # 保存自定义模型最佳阈值
        manual_best_threshold = selected.iloc[0]["Threshold"]

    print("-" * 66)

    # 6-2. sklearn 模型 每档阈值复用同一组验证集概率，便于单独观察阈值对漏报和误报的影响。
    rows2 = []
    y_prob = lr.predict_proba(X_val_scaled)[:, 1]
    for threshold in thresholds:
        y_pred = (y_prob >= threshold).astype(int)
        (_, fp, fn, _), (_, _, recall, f1) = manual_confusion_matrix(
            y_val,
            y_pred,
            verbose=False
        )
        rows2.append({
            "Threshold": threshold,
            "FN": fn,
            "FP": fp,
            "Recall": recall,
            "F1": f1,
        })

    print("sklearn模型 最佳阈值:")
    summary = pd.DataFrame(rows2)
    # 沿用手写模型的约束和排序规则，两套模型各自选出阈值。
    eligible = summary[summary["FN"] <= 2]
    if eligible.empty:
        sklearn_best_threshold = None
        print("sklearn模型 没有符合要求的阈值")
    else:
        selected = eligible.sort_values(by=["FP", "FN"]).head(1)
        # 小数位只在打印时格式化，表中的指标仍可按数值比较。
        print(selected.to_string(
            index=False,
            justify="right",
            formatters={
                "Threshold": "{:.2f}".format,
                "Recall": "{:.4f}".format,
                "F1": "{:.4f}".format,
            },
        ))

        # 保存sklearn模型最佳阈值
        sklearn_best_threshold = selected.iloc[0]["Threshold"]


    print("\n" + "=" * 88 + "\n")


    # 7-1. 测试集只用于最终评估，使用验证集上已经锁定的阈值。
    # None 表示没有合格阈值，只跳过当前模型的测试评估。
    if manual_best_threshold is None:
        print("自定义模型 没有符合要求的阈值")
    else:
        print(f"自定义模型 最佳阈值: {manual_best_threshold:.2f}")
        y_test_pred = predict(X_test_scaled, weights, intercept, manual_best_threshold)
        manual_confusion_matrix(y_test, y_test_pred, True)

    print("-" * 66)

    # 7-2. sklearn 使用自己在验证集上选定的阈值，独立判断是否评估。
    if sklearn_best_threshold is None:
        print("sklearn模型 没有符合要求的阈值")
    else:
        print(f"sklearn模型 最佳阈值: {sklearn_best_threshold:.2f}")
        y_test_pred = (lr.predict_proba(X_test_scaled)[:, 1] >= sklearn_best_threshold).astype(int)
        manual_confusion_matrix(y_test, y_test_pred, True)


if __name__ == "__main__":
    main()
