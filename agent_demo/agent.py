"""一次请求的有限决策循环。先检查业务约束，再执行动作，最后返回工具原始结果。"""

from dataclasses import replace

from . import tools
from .catalog import discover, match_skills
from .planner import Context, Planner, rule_plan
from .tools import result


def run(
    question: str,
    *,
    user_id: str,
    planner: Planner = rule_plan,
    max_steps: int = 3,
) -> dict:
    """user_id 由调用方提供。CLI 使用固定演示身份，服务化后从认证上下文取得。"""
    trace = []
    skill_name = None

    def stop(reply: dict, reason: str) -> dict:
        # 只记录有限的动作和状态，不输出整份提示词或模型内部推理。
        return {**reply, "skill": skill_name, "trace": trace, "stop_reason": reason}

    question = question.strip()
    matches = match_skills(question, discover())
    if len(matches) != 1:
        reason = "multiple_skills" if matches else "no_skill"
        return stop(result("clarify", "请一次提出一个受支持的问题。"), reason)

    skill = matches[0]
    skill_name = skill.name
    # 由应用绑定技能与工具，新增一个 Markdown 文件不会自动获得执行权限。
    if skill_name == "order-status":
        if any(word in question for word in ("修改", "退款", "取消", "删除", "退货", "改地址")):
            return stop(result("unsupported", "仅支持查询配送状态。"), "read_only")
        order_id = tools.order_id_from(question)
        if order_id is None:
            return stop(result("clarify", "请提供一个订单号，例如 ORD-0042。"), "order_id")
        # 演示中用本地字典模拟访问范围，拒绝后不发起工具调用。
        if not tools.can_view_order(order_id, user_id):
            return stop(result("unavailable", "无法查看该订单，请核对编号。"), "unavailable")
        ctx = Context(question, skill, "lookup_order", "order_id", order_id, None)
    elif skill_name == "csharp-manual":
        ctx = Context(question, skill, "ask_manual", "question", question, None)
    elif skill_name == "service-hours":
        # 命中技能只代表找到了候选。只读限制在决策和工具执行之前检查。
        if any(word in question for word in ("修改", "更改", "调整")):
            return stop(
                result("unsupported", "仅支持查询人工客服营业时间。"),
                "read_only",
            )
        # 保留原问题中的时段信息，后续用它核对决策器提交的参数。
        ctx = Context(question, skill, "get_hours", "question", question, None)
    else:
        return stop(result("unsupported", "该技能尚未绑定工具。"), "unbound_skill")

    observation = None
    for step in range(1, max_steps + 1):
        try:
            action = planner(ctx)
        except (ValueError, OSError):
            return stop(result("planner_error", "决策器不可用或响应格式错误。"), "planner_error")

        if action == {"action": "clarify"}:
            return stop(result("clarify", "请补充问题信息。"), "clarify")
        if action == {"action": "finish"} and observation is not None:
            # 最终答案、页码和引用都由工具提供，模型不能用自由文本替换它们。
            return stop(observation, "finished")

        # 严格比较完整动作，阻止多余参数、伪造订单号、未授权工具及提前结束。
        expected = {"action": "call", "tool": ctx.tool, "args": {ctx.argument: ctx.value}}
        if action != expected:
            return stop(result("blocked", "动作或参数未通过校验。"), "invalid_action")
        if observation is not None:
            return stop(result("blocked", "已停止重复调用。"), "duplicate_call")

        event = {"step": step, "tool": ctx.tool}
        trace.append(event)
        try:
            if ctx.tool == "lookup_order":
                observation = tools.lookup_order(order_id=ctx.value, user_id=user_id)
            elif ctx.tool == "ask_manual":
                observation = tools.ask_manual(question=ctx.value)
            elif ctx.tool == "get_hours":
                # 资料不足也是有效的查询结果，继续走统一的状态记录和结束流程。
                observation = tools.get_hours(question=ctx.value)
            else:
                return stop(result("blocked", "工具没有注册。"), "unregistered_tool")
        except (OSError, ImportError):
            event["status"] = "tool_error"
            return stop(result("tool_error", "工具不可用，请检查依赖和本地资源。"), "tool_error")
        event["status"] = observation["status"]
        ctx = replace(ctx, observed_status=observation["status"])

    return stop(result("blocked", "已达到决策步数上限。"), "step_limit")
