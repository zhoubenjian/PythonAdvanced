from sklearn.datasets import make_classification
from sklearn.metrics import confusion_matrix, f1_score
from sklearn.model_selection import train_test_split

from week02.logistic_regression.from_scratch import (
    binary_cross_entropy,
    fit,
    predict_proba,
)
from week02.logistic_regression.threshold_experiment import thresholds


def main() -> None:
    """训练逻辑回归，在验证集选阈值，再用测试集评估。"""
    # 固定随机种子，让实验可以复现。两个特征都用于容纳有效信息。
    features, labels = make_classification(
        n_samples=500,
        n_features=2,
        n_repeated=0,
        n_redundant=0,
        random_state=42,
    )

    # 两次分层拆分，使训练、验证和测试集的类别比例接近原始数据。
    X_train, X_temp, y_train, y_temp = train_test_split(
        features,
        labels,
        train_size=0.6,
        stratify=labels,
        random_state=42,
    )
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp,
        y_temp,
        test_size=0.5,
        stratify=y_temp,
        random_state=42,
    )

    weights, intercept, _ = fit(X_train, y_train)

    # 验证集概率只算一次，BCE 基于这组原始概率计算。
    val_probs = predict_proba(X_val, weights, intercept)
    print(f"验证集 BCE: {binary_cross_entropy(y_val, val_probs):.4f}")

    best_threshold = 0.5
    best_f1 = -1.0
    for threshold in thresholds:
        val_pred = (val_probs >= threshold).astype(int)
        score = f1_score(y_val, val_pred, zero_division=0)
        print(f"阈值: {threshold:.2f} | 验证集 F1: {score:.4f}")

        # 用未四舍五入的 F1 比较。同分时保留先出现的阈值。
        if score > best_f1:
            best_threshold = threshold
            best_f1 = score

    # 验证循环结束后，才用选定阈值评估测试集。
    test_probs = predict_proba(X_test, weights, intercept)
    test_pred = (test_probs >= best_threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_test, test_pred, labels=[0, 1]).ravel()

    print(f"选定阈值: {best_threshold:.2f} | 验证集 F1: {best_f1:.4f}")
    print(f"测试集 TP={tp}, FP={fp}, FN={fn}, TN={tn}")
    print(f"测试集 F1: {f1_score(y_test, test_pred, zero_division=0):.4f}")
    print(X_train.shape)
    print(X_val.shape)
    print(X_test.shape)


if __name__ == "__main__":
    main()
