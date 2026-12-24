def build_evidence(
    hits: list[dict],
    max_chunks: int = 3,
    max_chars: int = 1200,
) -> dict[int, dict]:
    """按检索排名收录完整片段，返回本次问答的引用编号与原文映射。"""
    # count 表示下一个可用的引用编号，从 1 开始，对应答案中的 [1]、[2] 等。
    count = 1
    total_chars = 0
    evidence = {}

    for hit in hits:
        if count > max_chunks:
            break

        chunk = hit['chunk']
        # strip() 只用于判空，保留原文的缩进和换行，方便核对代码片段。
        if not chunk.strip():
            continue

        # 预算只计算正文字符。刚好用满时保留，整块放不下时按排名停止。
        if total_chars + len(chunk) > max_chars:
            break

        # 引用来源取自检索结果。单独构建证据记录，避免改写候选或带入检索分数。
        chunk_id = hit['chunk_id']
        page = hit['page']
        evidence[count] = {
            "chunk_id": chunk_id,
            "page": page,
            "chunk": chunk,
        }

        # 仅在收录后更新计数，跳过空白片段也能保持编号连续。
        count += 1
        total_chars += len(chunk)

    return evidence
