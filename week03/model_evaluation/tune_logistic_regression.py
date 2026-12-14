import numpy as np

from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import recall_score, f1_score

from week03.model_evaluation.cross_validate_model import load_breast_cancer_data


if __name__ == "__main__":
    # 加载乳腺癌数据集
    X_train, X_val, X_test, y_train, y_val, y_test = load_breast_cancer_data()

    # 每折的训练集和验证集都尽量保持开发集中的良恶性样本比例。
    skskf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    # 合并原训练集和验证集作为开发集，交叉验证仅在开发集内进行。
    # 测试集单独保留，供最终评估使用。
    X_dev = np.concatenate((X_train, X_val), axis=0)
    y_dev = np.concatenate((y_train, y_val), axis=0)

    # C 越小，正则化越强。各组沿用同一随机种子和折划分，便于公平比较。
    c_list = [0.01, 0.1, 1, 10, 100]
    for c in c_list:
        # 每组重新收集分数，只汇总当前 C 的五折结果。
        recalls, f1_scores = [], []
        for fold, (train_idx, val_idx) in enumerate(skskf.split(X_dev, y_dev), start=1):
            # 每折新建模型。Pipeline 仅从当折训练样本估计均值和标准差，
            # 并用这组统计量转换当折验证样本，避免数据泄漏。
            model = make_pipeline(StandardScaler(), LogisticRegression(C=c))
            model.fit(X_dev[train_idx], y_dev[train_idx])

            # 取标签 1（恶性）的预测概率，达到 0.50 就判为恶性。
            val_prob = model.predict_proba(X_dev[val_idx])[:, 1]
            val_pred = (val_prob >= 0.50).astype(int)

            # Recall 衡量恶性样本的检出率，F1 综合恶性类别的精确率和召回率。
            recalls.append(recall_score(y_dev[val_idx], val_pred))
            f1_scores.append(f1_score(y_dev[val_idx], val_pred))
            print(f"第 {fold} 折 Recall={recalls[-1]:.4f}，F1={f1_scores[-1]:.4f}")

        # 均值反映整体表现，标准差反映各折之间的波动。
        print(f"C={c} Recall = {np.mean(recalls):.4f} ± {np.std(recalls):.4f}；F1 = {np.mean(f1_scores):.4f} ± {np.std(f1_scores):.4f}")
