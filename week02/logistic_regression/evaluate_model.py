import numpy as np

from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split


# 1. 固定随机种子，生成500个二分类样本
# ！！！（只有 2 个特征的二分类样本：显式设置 n_redundant（冗余特征）=0 和 n_repeated（重复特征）=0，确保总特征数为2）！！！
X, y = make_classification(
    n_samples=500,
    n_features=2,
    n_repeated=0,
    n_redundant=0,
    random_state=42
)


# 2. 划分
# 2-1.  训练集：60%，临时集（验证集 + 测试集）：40%
X_train, X_temp, y_train, y_temp = train_test_split(
    X,
    y,
    train_size=0.6,
    random_state=42,
)

# 2-2. 验证集：20%，测试集：20%
X_val, X_test, y_val, y_test = train_test_split(
    X_temp,
    y_temp,
    test_size=0.5,
    random_state=42,
)


if __name__ == "__main__":
    print(X_train.shape)
    print(X_val.shape)
    print(X_test.shape)

