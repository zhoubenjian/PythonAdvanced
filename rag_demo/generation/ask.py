"""从检索候选构建证据表，并为固定练习问题抽取带引用的原文。"""

import re


def build_evidence(
    hits: list[dict],
    max_chunks: int = 3,
    max_chars: int = 1200,
) -> dict[int, dict]:
    """按检索排名收录完整片段，返回本次问答的引用编号与原文映射。

    hits 应按相关性从高到低排列。max_chunks 限制片段数，max_chars 限制
    所有入选正文的字符总数。接入模型后，还需按模型的分词方式核算 token 数。
    """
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

        # 刚好用满时保留。下一块放不下就停止，避免截断定义或跳过高排名证据。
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


def extract_sentence(
    text: str,
    prefix: str,
) -> str | None:
    """从句首或行首匹配指定前缀，保留原文到中文句号为止。"""
    if not text.strip() or not prefix.strip():
        return None

    # 限制起点，避免从“取消装箱是将”中截出“装箱是将”。换行也允许作为标题后的起点。
    # 用非捕获组 (?:...) 匹配边界，group(1) 只取定义，排除前面的标点和空白。
    pattern = (
        r"(?:^|[。！？\r\n])\s*"
        rf"({re.escape(prefix)}"  # 将前缀中的 .、+ 等正则特殊字符按原文匹配。
        r"[^。！？]*。)"  # 允许正文跨行，但遇到问号或叹号时不能跨句寻找句号。
    )
    match = re.search(pattern, text)
    return match.group(1) if match else None


def local_answer(
    question: str,
    evidence: dict[int, dict],
) -> str | None:
    """为固定问题抽取两个定义，末尾附上同一条证据的引用编号。

    不支持的问题或缺少完整定义时返回 None，由调用方统一处理拒答。
    """

    question = question.strip()
    if not question or not evidence:
        return None

    # 练习版只支持这一道题，其他问题即使召回了相似文本也不作答。
    if question != "什么是装箱与拆箱？":
        return None

    # build_evidence 按检索排名插入，优先使用第一条能同时支持两个定义的证据。
    for evidence_id, item in evidence.items():
        chunk = item["chunk"]

        # 检索时可将“取消装箱”归一化为“拆箱”，引用时仍按手册原文抽取。
        boxing = extract_sentence(chunk, "装箱是将")
        unboxing = extract_sentence(chunk, "取消装箱将")

        # 当前片段不完整时继续检查下一条，避免让一个引用指向来自不同片段的定义。
        if not boxing or not unboxing:
            continue

        # 编号仅在本次证据表中有效，页码由调用方根据该编号回查。
        return f"{boxing}{unboxing} [{evidence_id}]"

    return None


if __name__ == "__main__":
    # 用合成片段验证抽取和引用规则，无需加载 PDF 索引。
    text = "装箱是将值类型转换为对象。取消装箱将提取值类型。"
    assert extract_sentence(text, "装箱是将") == "装箱是将值类型转换为对象。"
    assert extract_sentence(text, "取消装箱将") == "取消装箱将提取值类型。"
    assert extract_sentence(text, "委托") is None
    assert extract_sentence("装箱是将值类型", "装箱是将") is None

    # 子串重叠时要跳过误匹配，继续寻找后面的完整定义。
    misleading = "取消装箱是将对象还原为值类型的过程。取消装箱将从对象中提取值类型。"
    assert extract_sentence(misleading, "装箱是将") is None
    assert extract_sentence(misleading + text, "装箱是将") == "装箱是将值类型转换为对象。"

    question = "什么是装箱与拆箱？"

    evidence = {
        1: {
            "chunk_id": "p1038_01",
            "page": 1038,
            "chunk": (
                "装箱是将值类型转换为 object 类型的过程。"
                "取消装箱将从对象中提取值类型。"
            )
        }
    }

    # 正常回答
    answer = local_answer(question, evidence)
    print(answer)

    assert answer is not None
    assert "[1]" in answer

    # 空证据
    assert local_answer(question, {}) is None

    # 不支持的问题
    assert local_answer("Redis 如何实现分布式锁？", evidence) is None

    # 首条证据只讲拆箱，不能据此回答两个定义。
    incomplete = {"chunk_id": "example", "page": 1, "chunk": misleading}
    assert local_answer(question, {1: incomplete}) is None
    evidence2 = {1: incomplete, 2: evidence[1]}
    answer2 = local_answer(question, evidence2)

    assert answer2 == f"{evidence[1]['chunk']} [2]"
