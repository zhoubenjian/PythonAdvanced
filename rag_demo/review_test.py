'''
回顾与测试
'''
import pickle

from pathlib import Path
from sklearn.metrics.pairwise import cosine_similarity


def load_index(index_path: Path) -> dict:
    """从本地构建产物加载向量化器、索引矩阵和文本块。"""
    with index_path.open("rb") as file:
        return pickle.load(file)


def search_tfidf(
    query: str,
    index: dict,
    top_k: int = 5,
) -> list[dict]:
    """根据查询文本搜索索引，返回Top-K个结果。"""
    if not query.strip() or top_k <= 0:
        return []

    vectorizer = index['vectorizer']
    index_matrix = index['index_matrix']
    chunks = index['chunks']

    # 复用离线词表和 IDF 权重，使查询向量与索引矩阵的列一一对应。
    query_vector = vectorizer.transform([query])
    # 计算查询向量与索引矩阵中每个向量的余弦相似度
    cosine_similarities = cosine_similarity(query_vector, index_matrix)[0]

    # 按相似度降序排列，同分时保留原始行号顺序。
    ranked_index = (-cosine_similarities).argsort(kind="stable")
    # 取前top_k个索引
    top_k_ids = [i for i in ranked_index if cosine_similarities[i] > 0][:top_k]
    return [dict(chunk=chunks[i], score=cosine_similarities[i]) for i in top_k_ids]


if __name__ == '__main__':
    # 本地路径 加载索引
    index_path = Path(__file__).resolve().parent / 'data' / 'index.pkl'
    index = load_index(index_path)

    query = "LINQ"
    results = search_tfidf(query, index, top_k=5)
    print(results)
