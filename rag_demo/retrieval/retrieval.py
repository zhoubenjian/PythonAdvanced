import argparse
import pickle
import re
from math import isclose
from pathlib import Path

from sklearn.metrics.pairwise import cosine_similarity

from rag_demo.paths import INDEX_PATH


# C# 领域中文术语，用于补充英文标识符检索
CHINESE_TERMS = {
    "委托",
    "事件",
    "装箱",
    "拆箱",
    "值类型",
    "引用类型",
    "延迟执行",
}

# 将不同表达统一映射到标准术语
TERM_ALIASES = {
    "取消装箱": "拆箱",
}


def load_index(index_path: Path) -> dict:
    """从本地构建产物加载向量化器、索引矩阵和文本块。"""
    with index_path.open("rb") as file:
        return pickle.load(file)


def extract_terms(text: str) -> set[str]:
    """提取英文标识符及中文领域术语。"""
    if not text.strip():
        return set()

    # 先统一术语表达，避免将“取消装箱”误识别为“装箱”
    text = normalize_terms(text)

    # 统一英文大小写。末尾的 #? 保留 C# 中的井号，避免与 C 混淆。
    pattern = r"[A-Za-z_][A-Za-z0-9_]*#?"
    english_terms = set(re.findall(pattern, text.lower()))

    # 只保留当前文本包含的词。直接复制整张词表会让无关查询也匹配所有非空块。
    chinese_terms = {
        term for term in CHINESE_TERMS if term in text
    }

    # 用并集合并两类术语，同一个术语出现多次也只保留一份。
    return english_terms | chinese_terms


def normalize_terms(text: str) -> str:
    """将文本中的同义表达转换为标准术语。"""
    # 遍历别名映射，将不同表达统一为标准术语
    for alias, standard in TERM_ALIASES.items():
        text = text.replace(alias, standard)
    return text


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

    # 查询与文本块共用提取规则。查询没有可用术语时可以跳过全文扫描。
    query_terms = extract_terms(query)
    if not query_terms:
        return []

    hits = []
    for chunk in index["chunks"]:
        chunk_terms = extract_terms(chunk["chunk"])
        # 交集大小就是命中的不同术语数。例如同时命中“委托”和“事件”得 2 分。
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
    # 加载索引前先验证提取规则，覆盖大小写、混合输入、重复词和无匹配的情况。
    assert extract_terms("C#") == {"c#"}
    assert extract_terms("async ASYNC") == {"async"}
    assert extract_terms("IAsyncEnumerable") == {"iasyncenumerable"}
    assert extract_terms("") == set()
    assert extract_terms("   ") == set()
    assert extract_terms("委托和事件有什么关系？") == {"委托", "事件"}
    assert extract_terms("C# 中的值类型") == {"c#", "值类型"}
    assert extract_terms("事件和事件") == {"事件"}
    assert extract_terms("今天天气怎么样？") == set()

    # 验证术语归一化
    assert normalize_terms("取消装箱") == "拆箱"
    assert normalize_terms("装箱") == "装箱"
    assert normalize_terms("装箱与取消装箱") == "装箱与拆箱"

    # 验证归一化与关键词提取的组合效果
    assert extract_terms("取消装箱") == {"拆箱"}
    assert extract_terms("取消装箱与拆箱") == {"拆箱"}
    assert extract_terms("C# 装箱与取消装箱") == {
        "c#", "装箱", "拆箱"
    }

    # 验证幂等性
    text = "什么是取消装箱？"
    assert normalize_terms(normalize_terms(text)) == normalize_terms(text)

    # python -m rag_demo.retrieval "LINQ 查询" 将引号内的整句话传给 args.query。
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

    # 两路各取至多 10 个候选。下方切片只影响展示，第 6～10 名仍能参与 RRF 融合。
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
