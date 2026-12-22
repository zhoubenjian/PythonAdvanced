import json
from pathlib import Path

from rag_demo.retrieval import load_index, search_tfidf, search_keywords, fuse_rrf


def analyze_question(
        question: dict,
        index: dict,
        k: int = 5,
):
    """分析单个问题在不同检索方式下的排名及命中情况。"""
    if not 1 <= k <= 10:
        raise ValueError("k 必须在 1 到 10 之间")

    # 获取问题信息
    question_id = question["question_id"]
    query = question["question"]
    expected_pages = question["expected_pages"]

    # 两路检索
    tfidf_results = search_tfidf(query, index, top_k=10)
    keyword_results = search_keywords(query, index, top_k=10)

    # RRF 融合
    rrf_results = fuse_rrf(tfidf_results, keyword_results, top_k=10)

    rankings = {
        'TF-IDF': tfidf_results,
        'KEYWORD': keyword_results,
        'RRF': rrf_results,
    }

    print(f'问题编号：{question_id}')
    print(f'问题内容：{query}')
    print(f'预期页码：{expected_pages}')
    for method, results in rankings.items():
        print(f'\n[{method}]')

        if not results:
            print('无候选结果')
            continue

        print(
            f'{"Rank":<6}'
            f'{"Chunk ID":<15}'
            f'{"Page":<10}'
            f'{"Score":<15}'
            f'{"Hit":<8}'
        )

        for rank, hit in enumerate(results, start=1):
            # 得分
            score = hit["rrf_score"] if method == "RRF" else hit["score"]
            # 是否命中
            is_hit = hit["page"] in expected_pages
            print(
                f'{rank:<6}'
                f'{hit["chunk_id"]:<15}'
                f'{hit["page"]:<10}'
                f'{score:<15.6f}'
                f'{str(is_hit):<8}'
            )

            if rank == k:
                print(f' Top {k} '.center(54, '-'))


if __name__ == "__main__":
    # 加载问题数据
    base_dir = Path(__file__).resolve().parent
    questions_path = base_dir / 'step02' / 'questions.jsonl'
    with questions_path.open(encoding="utf-8") as file:
        questions = [json.loads(line) for line in file if line.strip()]

    index = load_index(base_dir / 'data' / 'index.pkl')
    analyze_question(questions[0], index)
