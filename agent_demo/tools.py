"""只读工具与业务校验。固定样本沿用 Week 12 的订单归属约定。"""

import re
from functools import lru_cache


ORDERS = {
    "ORD-0042": ("U1", "运输中"),
    "ORD-0043": ("U2", "已签收"),
}


def result(status: str, answer: str) -> dict:
    return {"status": status, "answer": answer, "citations": []}


def order_id_from(question: str) -> str | None:
    """仅接受原文中唯一的完整编号。中文可以紧邻编号，英文数字不能粘连。"""
    text = question.upper()
    ids = re.findall(r"(?<![A-Z0-9_])ORD-[0-9]{4}(?![A-Z0-9_])", text)
    if len(set(ids)) != 1 or len(ids) != text.count("ORD-"):
        return None
    return ids[0]


def can_view_order(order_id: str, user_id: str) -> bool:
    order = ORDERS.get(order_id)
    return order is not None and order[0] == user_id


def lookup_order(*, order_id: str, user_id: str) -> dict:
    # 工具层仍核对归属。未找到和无权查看使用相同的外部响应。
    if not can_view_order(order_id, user_id):
        return result("unavailable", "无法查看该订单，请核对编号。")
    return result("answered", f"订单 {order_id} 当前状态为{ORDERS[order_id][1]}。")


@lru_cache(maxsize=1)
def _load_index():
    # 只有查询手册时才依赖原项目环境，查订单无需安装 scikit-learn。
    from rag_demo.paths import INDEX_PATH
    from rag_demo.retrieval import load_index

    return load_index(INDEX_PATH)


def ask_manual(*, question: str) -> dict:
    from rag_demo.generation.ask import ask

    return ask(question, _load_index())


def get_hours(*, question: str) -> dict:
    """查询人工客服营业时间。"""

    # 样例仅提供工作日时段。这里按词匹配，无法推断任意日期的调休安排。
    unknown_days = (
        "节假日", "假期", "周末", "端午", "中秋",
        "周六", "周日", "春节", "国庆",
    )

    # 先处理明确提到的特殊时段，避免把工作日时间当成节假日安排。
    if any(word in question for word in unknown_days):
        return result(
            "insufficient_evidence",
            "资料不足，暂时无法确认该时段的营业时间。",
        )

    # 统一返回工作日营业时间，明确适用范围及时区。
    return result(
        "answered",
        "人工客服工作日营业时间为北京时间 09:00～18:00。",
    )
