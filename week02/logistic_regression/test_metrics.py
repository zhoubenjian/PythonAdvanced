import numpy as np
import pytest

from week02.logistic_regression.metrics import manual_confusion_matrix


def test_metrics() -> None:
    # 刻意让 FP 和 FN 不相等，避免两者写反时断言仍然通过。
    labels = np.array([1, 1, 0, 0])
    predictions = np.array([1, 1, 1, 0])

    counts, scores = manual_confusion_matrix(labels, predictions)

    assert counts == (2, 1, 0, 1)
    assert scores == pytest.approx((0.75, 2 / 3, 1.0, 0.8))


def test_metrics_without_predicted_positives() -> None:
    # 全部预测为负类，验证 Precision 和 F1 在分母为零时的约定。
    counts, scores = manual_confusion_matrix(
        np.array([1, 0]), np.array([0, 0])
    )

    assert counts == (0, 0, 1, 1)
    assert scores == pytest.approx((0.5, 0.0, 0.0, 0.0))

