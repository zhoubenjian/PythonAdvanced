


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


def extract_sentence(
        text: str,
        prefix: str,
) -> str | None:
    """从指定前缀开始，抽取至第一个中文句号的完整内容。"""

    # 校验正文及查找前缀
    if not text.strip() or not prefix.strip():
        return None

    # 查找前缀首次出现的位置
    start = text.find(prefix)
    if start == -1:
        return None

    # 从前缀所在位置开始查找句号
    end = text.find("。", start)
    if end == -1:
        return None

    # Python 切片左闭右开，+1是为了保留句号
    return text[start:end + 1]


def local_answer(
        question: str,
        evidence: dict[int, dict],
) -> str | None:
    """根据已有证据抽取原文回答，证据不足时返回 None。"""

    # 1. 校验问题及证据
    question = question.strip()

    # 2. 当前本地回答器仅支持固定练习问题
    if not question or not evidence:
        return None

    if question != "什么是装箱与拆箱？":
        return None

    # 3. 按检索排名依次遍历证据
    for evidence_id, item in evidence.items():
        chunk = item["chunk"]

        # 4. 从同一个证据片段中抽取两个定义
        boxing = extract_sentence(chunk, "装箱是将")
        unboxing = extract_sentence(chunk, "取消装箱将")

        # 5. 当前证据不完整，继续检查下一条
        if not boxing or not unboxing:
            continue

        # 6. 拼接答案，动态绑定当前证据编号
        return f"{boxing}{unboxing} [{evidence_id}]"

    # 7. 遍历全部证据后仍未找到有效答案
    return None


if __name__ == "__main__":

    text = "装箱是将值类型转换为对象。取消装箱将提取值类型。"
    assert extract_sentence(text, "装箱是将") == "装箱是将值类型转换为对象。"
    assert extract_sentence(text, "取消装箱将") == "取消装箱将提取值类型。"
    assert extract_sentence(text, "委托") is None
    assert extract_sentence("装箱是将值类型", "装箱是将") is None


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

    # 动态引用编号
    evidence2 = {2: evidence[1]}
    answer2 = local_answer(question, evidence2)

    assert answer2 is not None
    assert "[2]" in answer2
