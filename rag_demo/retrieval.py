import argparse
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
    """返回至多 top_k 个正分文本块，按余弦相似度降序排列。"""
    if not query.strip() or top_k <= 0:
        return []

    vectorizer = index["vectorizer"]
    index_matrix = index["index_matrix"]
    chunks = index["chunks"]

    # 复用离线词表和 IDF 权重，使查询向量与索引矩阵的列一一对应。
    query_vector = vectorizer.transform([query])
    # 相似度结果为 (1, 块数)，取第一行后下标 i 对应 chunks[i]。
    similarities = cosine_similarity(query_vector, index_matrix)[0]

    # 按相似度降序排列，同分时保留原始行号顺序。
    ranked_ids = (-similarities).argsort(kind="stable")
    top_k_ids = [i for i in ranked_ids if similarities[i] > 0][:top_k]
    # 为本次查询复制元数据并附上分数，供后续查询继续复用原索引。
    return [dict(chunks[i], score=float(similarities[i])) for i in top_k_ids]


if __name__ == "__main__":
    # 先解析参数，让 --help 和参数校验在读取索引文件前完成。
    parser = argparse.ArgumentParser(description="检索 C# 手册")
    parser.add_argument("query", help="要检索的问题")
    args = parser.parse_args()

    index_path = Path(__file__).resolve().parent / "data" / "index.pkl"
    index = load_index(index_path)

    index_matrix = index["index_matrix"]
    chunks = index["chunks"]
    build_info = index["build_info"]

    print(f"索引矩阵：{index_matrix.shape}")
    print(f"文本切块：{len(chunks)}")
    print(f"构建环境：{build_info}")

    assert index_matrix.shape[0] == len(chunks)


    '''
    示例：
    python3 -m rag_demo.retrieval "async await"
    python -m rag_demo.retrieval "LINQ"
    '''
    hits = search_tfidf(args.query, index)
    for hit in hits:
        # 保留原文换行，只把终端预览压成一行。
        preview = hit["chunk"][:80].replace("\n", " ")
        print(f"{hit['chunk_id']} | 第 {hit['page']} 页 | {hit['score']:.5f} | {preview}")
