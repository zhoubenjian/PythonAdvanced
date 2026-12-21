import json
from pathlib import Path

from rag_demo.retrieval import load_index, search_tfidf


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
    ranks = []
    for row in questions:
        hits = search_tfidf(row['question'], index, top_k=k)
        question_id = row['question_id']
        expected_pages = row['expected_pages']

        # 空页码列表表示手册外题，此类题只记录候选数。
        if not expected_pages:
            print(f'{question_id}手册外题，候选数{len(hits)}')
            continue

        rank = first_hit_rank(hits, expected_pages, k=k)
        # 未命中的可答题留在列表中，汇总时仍计入分母。
        ranks.append(rank)
        print(f'{question_id}首次命中名次{rank}')

    return ranks


if __name__ == '__main__':
    base_dir = Path(__file__).resolve().parent
    questions_path = base_dir / 'step02' / 'questions.jsonl'

    # JSONL 每行是一道题。索引加载一次，供所有查询复用。
    with questions_path.open(encoding='utf-8') as file:
        questions = [json.loads(line) for line in file if line.strip()]

    index = load_index(base_dir / "data/index.pkl")
    ranks = batch_first_hit_rank(questions, index)

    if ranks:
        hit_count = sum(rank is not None for rank in ranks)
        # MRR 对所有可答题取平均，未命中题的倒数名次贡献为 0。
        mrr = sum(1 / rank for rank in ranks if rank is not None) / len(ranks)
        print(f'Hit@5 = {hit_count / len(ranks):.4f}')
        print(f'MRR@5 = {mrr:.4f}')
