import argparse
import pickle
import re
from math import isclose
from pathlib import Path

from sklearn.metrics.pairwise import cosine_similarity

from rag_demo.paths import INDEX_PATH


def load_index(index_path: Path) -> dict:
    """从本地构建产物加载向量化器、索引矩阵和文本块。"""
    with index_path.open("rb") as file:
        return pickle.load(file)


def extract_terms(text: str) -> set[str]:
    """从文本中提取术语，忽略大小写和保留井号。"""
    if not text.strip():
        return set()

    pattern = r"[A-Za-z_][A-Za-z0-9_]*#?"
    return set(re.findall(pattern, text.lower()))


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


def search_keywords(
    query: str,
    index: dict,
    top_k: int = 10,
) -> list[dict]:
    """按命中的不同关键词数降序返回至多 top_k 个文本块。"""
    if not query.strip() or top_k <= 0:
        return []

    # 忽略大小写并保留 C# 的井号。集合让重复出现的术语只计一次。
    query_terms = extract_terms(query)
    if not query_terms:
        return []

    hits = []
    for chunk in index["chunks"]:
        chunk_terms = extract_terms(chunk["chunk"])
        score = len(query_terms & chunk_terms)
        if score > 0:
            hits.append(dict(chunk, score=score))

    # Python 的排序是稳定的，同分时沿用索引中的块顺序。
    hits.sort(key=lambda hit: hit["score"], reverse=True)
    return hits[:top_k]


def fuse_rrf(
    tfidf_hits: list[dict],
    keyword_hits: list[dict],
    top_k: int = 5,
) -> list[dict]:
    """融合（Reciprocal Rank Fusion, RRF）两路已排序的结果，按 RRF 得分返回至多 top_k 个文本块。"""
    if top_k <= 0:
        return []

    fused = {}
    for hits in (tfidf_hits, keyword_hits):
        # 每路单独去重，同一个块在两路各命中一次时可以累计两次贡献。
        seen = set()
        for rank, hit in enumerate(hits, start=1):
            chunk_id = hit["chunk_id"]
            if chunk_id in seen:
                continue
            seen.add(chunk_id)

            if chunk_id not in fused:
                # 复制元数据，以便独立存放融合分数。
                fused[chunk_id] = dict(hit, rrf_score=0.0)

            # 名次从 1 开始。两路用同一公式计分，原始分数可以采用不同尺度。
            fused[chunk_id]["rrf_score"] += 1 / (60 + rank)

    # 融合分数相同时按块 ID 升序，保证结果顺序固定。
    ranked = sorted(
        fused.values(),
        key=lambda hit: (-hit["rrf_score"], hit["chunk_id"]),
    )
    return ranked[:top_k]


def main() -> None:
    """从命令行读取问题，展示双路检索与融合排名。"""
    assert extract_terms("C#") == {"c#"}
    assert extract_terms("async ASYNC") == {"async"}
    assert extract_terms("IAsyncEnumerable") == {"iasyncenumerable"}
    assert extract_terms("") == set()
    assert extract_terms("   ") == set()

    # 先解析参数，让 --help 和参数校验在读取索引文件前完成。
    parser = argparse.ArgumentParser(description="检索 C# 手册")
    parser.add_argument("query", help="要检索的问题")
    args = parser.parse_args()

    index = load_index(INDEX_PATH)

    index_matrix = index["index_matrix"]
    chunks = index["chunks"]
    build_info = index["build_info"]

    print(f"索引矩阵：{index_matrix.shape}")
    print(f"文本切块：{len(chunks)}")
    print(f"构建环境：{build_info}")

    assert index_matrix.shape[0] == len(chunks)

    # 两路各检索一次。终端展示部分单路结果，RRF 使用两路完整的候选排名。
    tfidf_hits = search_tfidf(args.query, index, top_k=10)
    keyword_hits = search_keywords(args.query, index, top_k=10)
    for hit in tfidf_hits[:5]:
        # 保留原文换行，只把终端预览压成一行。
        preview = hit["chunk"][:80].replace("\n", " ")
        print(f"{hit['chunk_id']} | 第 {hit['page']} 页 | {hit['score']:.5f} | {preview}")

    print([(hit["chunk_id"], hit["score"]) for hit in keyword_hits[:3]])

    # 用可手算的名次核对跨路累加，再融合真实查询的候选。
    a, b, c = ({"chunk_id": chunk_id} for chunk_id in ("a", "b", "c"))
    hits = fuse_rrf([a, b], [b, c])

    assert [hit["chunk_id"] for hit in hits] == ["b", "a", "c"]
    assert isclose(hits[0]["rrf_score"], 1 / 62 + 1 / 61)

    rrf_hits = fuse_rrf(tfidf_hits, keyword_hits, top_k=5)
    print("RRF:", [(hit["chunk_id"], round(hit["rrf_score"], 6)) for hit in rrf_hits])


if __name__ == "__main__":
    main()
