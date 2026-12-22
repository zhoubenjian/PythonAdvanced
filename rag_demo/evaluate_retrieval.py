import json
from pathlib import Path

from rag_demo.retrieval import load_index, search_tfidf, search_keywords, fuse_rrf


def first_hit_rank(hits, expected_pages, k=5):
    """返回前 k 个候选中首次命中标注页的名次，未命中时返回 None。"""
    if k <= 0:
        return None

    # 名次从 1 开始，命中任一标注页即可计分。
    for rank, hit in enumerate(hits[:k], start=1):
        if hit['page'] in expected_pages:
            return rank

    return None


def batch_first_hit_rank(questions, index, k=5):
    """返回各道可答题的首次命中名次，并记录手册外题的候选数。"""
    if k < 1 or k > 10:
        raise ValueError(f'k 必须在 1 到 10 之间，当前值为 {k}')

    ranks = {
        "TF-IDF": [],
        "关键词": [],
        "RRF": []
    }

    for row in questions:
        tfidf_hits = search_tfidf(row["question"], index, top_k=10)
        keyword_hits = search_keywords(row["question"], index, top_k=10)
        rankings = {
            "TF-IDF": tfidf_hits[:k],
            "关键词": keyword_hits[:k],
            "RRF": fuse_rrf(tfidf_hits, keyword_hits, top_k=k),
        }

        question_id = row["question_id"]
        expected_pages = row["expected_pages"]

        for method, hits in rankings.items():
            if not expected_pages:
                print(f'{question_id} {method} 候选数 {len(hits)}')
                continue
            rank = first_hit_rank(hits, expected_pages, k=k)

            # 未命中的可答题保留 None，确保统计分母正确
            ranks[method].append(rank)
            print(f'{question_id} {method} 首次命中名次 {rank}')

    return ranks


if __name__ == '__main__':
    # 加载问题数据
    base_dir = Path(__file__).resolve().parent
    questions_path = base_dir / 'step02' / 'questions.jsonl'

    # JSONL 每行是一道题。索引加载一次，供所有查询复用。
    with questions_path.open(encoding='utf-8') as file:
        questions = [json.loads(line) for line in file if line.strip()]

    index = load_index(base_dir / "data/index.pkl")
    ranks = batch_first_hit_rank(questions, index, k=5)

    print()
    for method, method_ranks in ranks.items():
        if not method_ranks:
            continue
        hit_count = sum(rank is not None for rank in method_ranks)
        mrr = sum(1 / rank for rank in method_ranks if rank is not None) / len(method_ranks)

        total = len(method_ranks)
        print(f'{method} Hit@5 = {hit_count}/{total} = {hit_count / total:.4f}')
        print(f'{method} MRR@5 = {mrr:.4f}')

        print('-'  * 50)
