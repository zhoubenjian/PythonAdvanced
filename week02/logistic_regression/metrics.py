import numpy as np

from numpy.typing import NDArray


labels = np.array([1, 1, 1, 0, 0, 0])
preds = np.array([1, 0, 1, 1, 0, 0])


def manual_confusion_matrix(
    y_true: NDArray[int],
    y_pred: NDArray[int],
    verbose: bool = True,
) -> tuple[tuple[int, int, int, int], tuple[float, float, float, float]]:
    """返回 (TP, FP, FN, TN) 和 (Accuracy, Precision, Recall, F1)。

    verbose=False 时只返回结果，便于汇总多组指标。
    """

    # 校验样本一一对应，避免 zip 静默截断，也确保 Accuracy 的分母非零。
    if y_true.ndim != 1 or y_pred.ndim != 1:
        raise ValueError("真实标签和预测类别必须是一维数组")
    if y_true.shape != y_pred.shape or y_true.size == 0:
        raise ValueError("真实标签和预测类别必须等长且非空")

    # 先确认标签和预测都只含 0 或 1，计数时最后一个分支才确定为 TN。
    if not (np.isin(y_true, (0, 1)).all() and np.isin(y_pred, (0, 1)).all()):
        raise ValueError("真实标签和预测类别必须是 0 或 1")

    # T/F 看预测是否正确，P/N 看预测为正类（1）还是负类（0）。
    tp, fp, fn, tn = 0, 0, 0, 0

    for t, p in zip(y_true, y_pred):
        if t == 1 and p == 1:
            tp += 1
        elif t == 1 and p == 0:
            fn += 1
        elif t == 0 and p == 1:
            fp += 1
        else:
            tn += 1

    # 准确率（Accuracy）：所有预测正确的样本占总样本的比例
    accuracy = (tp + tn) / (tp + fp + fn + tn)

    # 精确率（Precision）：模型预测为正类的样本中，实际为正类的比例（强调减少误报 FP）
    # 没有预测正类时 Precision 未定义，本练习约定为 0.0。
    precision = 0.0 if (tp + fp) == 0 else tp / (tp + fp)

    # 召回率（Recall）：实际为正类的样本中，被模型正确预测出来的比例（强调减少漏报 FN）
    # 没有真实正类时 Recall 未定义，本练习约定为 0.0。
    recall = 0.0 if (tp + fn) == 0 else tp / (tp + fn)

    # F1分数（F1-Score）：精确率和召回率的调和平均数，用于综合评估模型在两者之间的平衡
    # 两项均为零时调和平均数的分母为零，本练习约定 F1 为 0.0。
    f1_score = 0.0 if (precision == 0 and recall == 0) else (2 * precision * recall) / (precision + recall)

    if verbose:
        print(f'******* tp(真正例): {tp}, fp(假正例): {fp}, fn(假负例): {fn}, tn(真负例): {tn} *******\n')

        print(f'manual accuracy(准确率)：{accuracy:.4f}')
        print(f'manual precision(精确率)：{precision:.4f}')
        print(f'manual recall(召回率)：{recall:.4f}')
        print(f'manual f1_score：(调和平均值)：{f1_score:.4f}')

    return (tp, fp, fn, tn), (accuracy, precision, recall, f1_score)


if __name__ == '__main__':
    manual_confusion_matrix(labels, preds)
