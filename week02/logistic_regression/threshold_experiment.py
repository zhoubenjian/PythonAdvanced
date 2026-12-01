import numpy as np


# 标签（真实值）
labels = np.array([1, 0, 1, 0, 1, 0])
# 预测概率
probs = np.array([0.90, 0.80, 0.60, 0.40, 0.35, 0.10])
# 阈值
thresholds = [0.3, 0.5, 0.7]


def threshold_experiment():
    # BCE 基于真实标签和固定概率，分类阈值只影响预测类别。
    eps = 1e-15
    probs_clipped = np.clip(probs, eps, 1-eps)
    bce = -np.mean(labels * np.log(probs_clipped) + (1- labels) * np.log(1 - probs_clipped))
    print(f'BCE（二元交叉熵，三档阈值共用）: {bce:.4f}')
    print('=' * 66)

    for threshold in thresholds:
        # 达到阈值即判为正类。FN 是漏报，FP 是误报。
        tp, fp, fn, tn = 0, 0, 0, 0
        for label, prob in zip(labels, probs):
            if label == 1 and (prob >= threshold).astype(int) == 1:
                tp += 1
            elif label == 1 and (prob >= threshold).astype(int) == 0:
                fn += 1
            elif label == 0 and (prob >= threshold).astype(int) == 1:
                fp += 1
            else:
                tn += 1
        print(f"Threshold: {threshold}, TP（True Positive真正例）: {tp}, FP（False Positive假正例）: {fp}, "
              f"FN（False Negative假负例）: {fn}, TN（True Negative真负例）: {tn}")

        # 准确率（Accuracy）：所有预测正确的样本占总样本的比例
        accuracy = 0.0 if (tp + fp + fn + tn == 0) else (tp + tn) / (tp + tn + fp + fn)
        print(f'Accuracy（准确率）: {accuracy:.4f}')

        # 精确率（Precision）：模型预测为正类的样本中，实际为正类的比例（强调减少误报 FP）
        precision = 0.0 if (tp + fp) == 0 else tp / (tp + fp)
        print(f'Precision（精确率）: {precision:.4f}')

        # 召回率（Recall）：实际为正类的样本中，被模型正确预测出来的比例（强调减少漏报 FN）
        recall = 0.0 if (tp + fn) == 0 else tp / (tp + fn)
        print(f'Recall（召回率）: {recall:.4f}')

        # F1分数（F1-Score）：精确率和召回率的调和平均数，用于综合评估模型在两者之间的平衡
        f1_score = 0.0 if (precision + recall) == 0 else (2 * precision * recall) / (precision + recall)
        print(f'F1-Score（调和平均值）: {f1_score:.4f}')

        print('=' * 66)


if __name__ == '__main__':
    threshold_experiment()
