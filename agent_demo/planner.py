"""两种决策器使用同一份动作约定，工具执行权始终留在应用内。"""

import json
from collections.abc import Callable
from dataclasses import dataclass
from http.client import HTTPConnection, HTTPException

from .catalog import Skill


@dataclass(frozen=True)
class Context:
    question: str
    skill: Skill
    tool: str
    argument: str
    value: str
    observed_status: str | None


Planner = Callable[[Context], dict]


def rule_plan(ctx: Context) -> dict:
    """可复现的离线基线。只执行明确规则，不解释自然语言指令。"""
    if ctx.observed_status is not None:
        return {"action": "finish"}
    return {"action": "call", "tool": ctx.tool, "args": {ctx.argument: ctx.value}}


def ollama_planner(model: str) -> Planner:
    """显式选用的本机适配器。仅把当前问题、选中技能和结果状态交给模型。"""
    def plan(ctx: Context) -> dict:
        # 工具返回的订单详情、文档正文和身份信息都无需回传给决策器。
        payload = {
            "model": model,
            "stream": False,
            "format": "json",
            "options": {"temperature": 0},
            "system": (
                ctx.skill.instructions()
                + '\n只返回一个 JSON 对象。首次请求可用动作 '
                + '{"action":"call","tool":"工具名","args":{"参数名":"参数值"}}。'
                + '已获得结果时返回 {"action":"finish"}。'
                + '需要用户补充信息时返回 {"action":"clarify"}。'
            ),
            "prompt": json.dumps({
                "question": ctx.question,
                "tool": ctx.tool,
                "argument": ctx.argument,
                "observed_status": ctx.observed_status,
            }, ensure_ascii=False),
        }
        conn = HTTPConnection("127.0.0.1", 11434, timeout=30)
        try:
            conn.request("POST", "/api/generate", json.dumps(payload),
                         {"Content-Type": "application/json"})
            response = conn.getresponse()
            if response.status != 200:
                raise ValueError(f"Ollama HTTP {response.status}")
            data = json.load(response)
            if not isinstance(data, dict) or not isinstance(data.get("response"), str):
                raise ValueError("缺少 Ollama response")
            return json.loads(data["response"])
        except HTTPException as exc:
            raise ValueError("Ollama 响应异常") from exc
        finally:
            conn.close()

    return plan
