import numpy as np
import pandas as pd
from numpy.typing import NDArray

from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import recall_score, f1_score


def load_breast_cancer_data(
        train_size: float = 0.6,
        test_size: float = 0.5,
        random_state: int = 42,
) -> (tuple[NDArray[float], NDArray[float], NDArray[float], NDArray[int], NDArray[int], NDArray[int]]):
    '''
    加载乳腺癌数据集，返回训练集、验证集、测试集、训练标签、验证标签、测试标签。
    :param train_size: 训练集占比，默认 0.6。
    :param test_size: 测试集占比，默认 0.5。
    :param random_state: 随机种子，默认 42。
    :return: 训练集、验证集、测试集、训练标签、验证标签、测试标签。
    '''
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
        train_size=train_size,
        stratify=y,
        random_state=random_state,
    )

    # 2-2. 对临时集再次按标签分层，平分为验证集和测试集。
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp,
        y_temp,
        test_size=test_size,
        stratify=y_temp,
        random_state=random_state,
    )

    return X_train, X_val, X_test, y_train, y_val, y_test


if __name__ == "__main__":
    X_train, X_val, X_test, y_train, y_val, y_test = load_breast_cancer_data()
    print(f"X_train.shape: {X_train.shape}, "
          f"X_val.shape: {X_val.shape}, "
          f"X_test.shape: {X_test.shape}, "
          f"y_train.shape: {y_train.shape}, "
          f"y_val.shape: {y_val.shape}, "
          f"y_test.shape: {y_test.shape}")

    skskf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    X_dev = np.concatenate((X_train, X_val), axis=0)
    y_dev = np.concatenate((y_train, y_val), axis=0)

    recalls, f1_scores = [], []
    for fold, (train_idx, val_idx) in enumerate(skskf.split(X_dev, y_dev), start=1):
        model = make_pipeline(StandardScaler(), LogisticRegression())
        # 标准化器在当折训练样本上拟合，避免使用当折验证数据的统计量
        model.fit(X_dev[train_idx], y_dev[train_idx])

        val_prob = model.predict_proba(X_dev[val_idx])[:, 1]
        val_pred = (val_prob >= 0.50).astype(int)

        # 用本折的真实标签和预测标签计算指标。
        recalls.append(recall_score(y_dev[val_idx], val_pred))
        f1_scores.append(f1_score(y_dev[val_idx], val_pred))
        print(f"第 {fold} 折 Recall={recalls[-1]:.4f}，F1={f1_scores[-1]:.4f}")
    print(f"Recall = {np.mean(recalls):.4f} ± {np.std(recalls):.4f}")
    print(f"F1     = {np.mean(f1_scores):.4f} ± {np.std(f1_scores):.4f}")
