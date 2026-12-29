"""本地抽取式问答，按本次检索证据校验引用并回填来源。"""

import json
import re

from collections.abc import Callable

from rag_demo.paths import INDEX_PATH
from rag_demo.retrieval import fuse_rrf, load_index, search_keywords, search_tfidf


AnswerGenerator = Callable[
    [str, dict[int, dict]],
    str | None,
]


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


def extract_citation_ids(answer: str) -> list[int]:
    """按首次出现顺序提取不重复的数字编号，合法性由证据表决定。"""

    if not answer.strip():
        return []

    # 保留 [0]、[99] 等数字引用，让校验阶段能发现错误，避免只留下合法编号。
    matches = re.findall(r"\[(\d+)\]", answer)

    # 转为整数后与证据表的键类型一致。字典保留插入顺序，[2][1][2] 得到 [2, 1]。
    citation_ids = [int(match) for match in matches]
    return list(dict.fromkeys(citation_ids))


def validate_citations(
        citation_ids: list[int],
        evidence: dict[int, dict],
) -> list[dict] | None:
    """校验编号是否存在并回填来源。原文是否支持答案中的结论需要单独核对。"""

    # 缺少引用或证据时，无法验证回答来源
    if not citation_ids or not evidence:
        return None

    citations = []

    for citation_id in citation_ids:
        # 即使前面的编号合法，也要整体拒答，避免正文留下无法追溯的引用。
        if citation_id not in evidence:
            return None

        item = evidence[citation_id]

        # [1] 是本次请求的临时编号。页码和块 ID 一律从对应的检索记录回填。
        citations.append({
            "citation_id": citation_id,
            "chunk_id": item["chunk_id"],
            "page": item["page"],
        })

    return citations


def insufficient_evidence() -> dict:
    """统一构造证据不足时的响应。"""
    return {
        'status': 'insufficient_evidence',
        'answer': '资料不足，无法基于手册回答。',
        'citations': []
    }


def mock_valid_answer(
        question: str,
        evidence: dict[int, dict],
) -> str | None:
    """模拟带有合法引用的回答。"""
    return '装箱是将值类型转换为对象。[1]'


def mock_no_citation_answer(
    question: str,
    evidence: dict[int, dict],
) -> str | None:
    """模拟没有引用的回答。"""
    return '装箱是将值类型转换为对象。'


def mock_invalid_answer(
        question: str,
        evidence: dict[int, dict],
) -> str | None:
    """模拟带有越界引用的回答。"""
    return '装箱是将值类型转换为对象。[99]'


def ask(
        question: str,
        index: dict,
        answer_generator: AnswerGenerator | None = None,
) -> dict:
    """串联检索、证据构建、回答生成、引用校验及统一拒答。"""

    # 空白问题直接拒答，避免执行两路检索。
    if not question.strip():
        return insufficient_evidence()

    # 复用调用方加载的索引，两路各取最多 10 条候选，保留各自的排名。
    tfidf_hits = search_tfidf(question, index, top_k=10)
    keyword_hits = search_keywords(question, index, top_k=10)

    # 两路原始分数的尺度不同，RRF 按名次融合，默认保留前 5 个块。
    fused_hits = fuse_rrf(tfidf_hits, keyword_hits)

    # 只给预算内的完整片段分配编号，后续生成与校验共用这一张证据表。
    evidence = build_evidence(fused_hits)
    if not evidence:
        return insufficient_evidence()

    # 优先使用自定义回答器，若无则使用本地回答器。
    if answer_generator is None:
        answer_generator = local_answer

    # 统一调用选定的回答器。
    answer = answer_generator(question, evidence)

    if not answer:
        return insufficient_evidence()

    # 无引用与编号越界都由 validate_citations 处理，失败时不对外返回原答案。
    citation_ids = extract_citation_ids(answer)
    citations = validate_citations(citation_ids, evidence)
    if not citations:
        return insufficient_evidence()

    return {
        'status': 'answered',
        'answer': answer,
        'citations': citations,
    }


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

    # 提取阶段只处理格式和顺序，暂不判断编号是否存在。
    assert extract_citation_ids("答案[1]") == [1]
    assert extract_citation_ids("答案[1][2]") == [1, 2]
    assert extract_citation_ids("答案[2][1][2]") == [2, 1]
    assert extract_citation_ids("答案[1038]") == [1038]
    assert extract_citation_ids("无引用") == []
    assert extract_citation_ids("") == []
    assert extract_citation_ids("答案[abc]") == []
    assert extract_citation_ids("答案[0]") == [0]

    question = "什么是装箱与拆箱？"

    evidence = {
        1: {
            "chunk_id": "p1038_01",
            "page": 1038,
            "chunk": (
                "装箱是将值类型转换为 object 类型的过程。"
                "取消装箱将从对象中提取值类型。"
            ),
        },

        2: {
            "chunk_id": "p1040_01",
            "page": 1040,
            "chunk": "装箱和取消装箱过程需要进行大量的计算。"
        }
    }

    # 正常回答
    answer = local_answer(question, evidence)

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

    # 单个合法引用应回填原始块 ID 和页码。
    assert validate_citations([1], evidence) == [
        {
            "citation_id": 1,
            "chunk_id": "p1038_01",
            "page": 1038
        }
    ]
    # 多个合法引用，保持原始顺序
    assert validate_citations([2, 1], evidence) == [
        {
            "citation_id": 2,
            "chunk_id": "p1040_01",
            "page": 1040
        },
        {
            "citation_id": 1,
            "chunk_id": "p1038_01",
            "page": 1038
        }
    ]
    # 空引用
    assert validate_citations([], evidence) is None
    # 空证据
    assert validate_citations([1], {}) is None
    # 非法编号
    assert validate_citations([0], evidence) is None
    # 越界编号
    assert validate_citations([99], evidence) is None
    # 合法与非法引用混合
    assert validate_citations([1, 99], evidence) is None


    # 以下用真实索引验证完整流程。索引只加载一次，供三个问题复用。
    index = load_index(INDEX_PATH)

    # 正常问题
    question = "什么是装箱与拆箱？"

    # 1. 默认回答器
    result = ask(question, index)
    # 格式化输出 JSON，保留中文
    print(json.dumps(result, ensure_ascii=False, indent=4))

    # 同时核对正文中的编号和结构化来源，防止引用被映射到同页的其他块。
    assert result["status"] == "answered"
    assert "[1]" in result["answer"]
    assert result["citations"] == [
        {
            "citation_id": 1,
            "chunk_id": "p1038_01",
            "page": 1038,
        }
    ]
    assert result["status"] == "answered"

    # 2. 模拟合法引用
    result = ask(question, index, mock_valid_answer)
    assert result["status"] == "answered"
    assert result["answer"] == "装箱是将值类型转换为对象。[1]"
    assert result["citations"][0]["page"] == 1038

    # 3. 模拟越界引用
    result = ask(question, index, mock_invalid_answer)
    assert result["status"] == "insufficient_evidence"
    assert result["citations"] == []

    # 4. 模拟无引用
    result = ask(question, index, mock_no_citation_answer)
    assert result["status"] == "insufficient_evidence"
    assert result["citations"] == []

    # 手册外问题
    result = ask("Redis 如何实现分布式锁？", index)

    assert result["status"] == "insufficient_evidence"
    assert result["citations"] == []

    # 空白问题
    result = ask("   ", index)

    assert result["status"] == "insufficient_evidence"
