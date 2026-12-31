"""不依赖大模型和 PDF 的回归用例。直接从仓库根目录运行 pytest。"""

import json
from unittest.mock import Mock, patch

import pytest

from agent_demo import tools
from agent_demo.agent import run
from agent_demo.catalog import discover
from agent_demo.planner import ollama_planner


ORDER = "订单 ORD-0042 到哪了？"
CALL = {"action": "call", "tool": "lookup_order", "args": {"order_id": "ORD-0042"}}


def test_order_observation_then_finish():
    planner = Mock(side_effect=[CALL, {"action": "finish"}])
    reply = run(ORDER, user_id="U1", planner=planner)
    assert reply["skill"] == "order-status"
    assert reply["stop_reason"] == "finished"
    assert "运输中" in reply["answer"]
    assert reply["trace"] == [{"step": 1, "tool": "lookup_order", "status": "answered"}]
    # 第一次决策没有观察结果，第二次可以根据工具状态停止。
    assert [call.args[0].observed_status for call in planner.call_args_list] == [None, "answered"]


@pytest.mark.parametrize(("question", "reason"), [
    ("今天天气怎么样", "no_skill"),
    ("查一下物流", "order_id"),
    ("订单 ORD-00421", "order_id"),
    ("订单 ORD-0042 和 ORD-0043", "order_id"),
    ("帮我取消订单 ORD-0042", "read_only"),
    ("查询 ORD-0043", "unavailable"),
    ("订单 ORD-0042 和 C# 装箱", "multiple_skills"),
])
def test_stop_before_planning(question, reason):
    planner = Mock()
    with patch.object(tools, "lookup_order") as lookup:
        reply = run(question, user_id="U1", planner=planner)
    assert reply["stop_reason"] == reason
    assert reply["trace"] == []
    planner.assert_not_called()
    lookup.assert_not_called()


@pytest.mark.parametrize("proposal", [
    {"action": "finish"},
    {**CALL, "tool": "ask_manual"},
    {**CALL, "args": {"order_id": "ORD-0043"}},
    {**CALL, "args": {"order_id": "ORD-0042", "user_id": "U2"}},
    {"action": "call", "args": {}},
    None,
])
def test_invalid_proposal_cannot_call_tool(proposal):
    reply = run(ORDER, user_id="U1", planner=lambda ctx: proposal)
    assert reply["stop_reason"] == "invalid_action"
    assert reply["trace"] == []


@pytest.mark.parametrize(
    ("question", "expected_status", "expected_calls"),
    [
        ("人工客服几点上班？", "answered", 1),
        ("工作日客服营业时间？", "answered", 1),
        ("节假日客服几点上班？", "insufficient_evidence", 1),
        ("周末客服几点上班？", "insufficient_evidence", 1),
        ("春节客服几点上班？", "insufficient_evidence", 1),
        ("帮我修改客服营业时间", "unsupported", 0),
    ],
)
def test_service_hours(
    question: str,
    expected_status: str,
    expected_calls: int,
) -> None:
    """节假日需查询后判断资料不足，修改请求应在查询前被拦截。"""
    # wraps 保留真实返回值，同时记录工具是否收到原始问题。
    with patch.object(tools, "get_hours", wraps=tools.get_hours) as get_hours:
        reply = run(question, user_id="U1")

    assert reply["skill"] == "service-hours"
    assert reply["status"] == expected_status

    # trace 由应用自行维护，单独检查实际调用次数能发现漏记或重复记录。
    assert get_hours.call_count == expected_calls
    assert len(reply["trace"]) == expected_calls

    if expected_calls == 1:
        get_hours.assert_called_once_with(question=question)
        assert reply["trace"][0]["tool"] == "get_hours"
        assert reply["trace"][0]["status"] == expected_status
        assert reply["stop_reason"] == "finished"
    else:
        # 修改请求应在调用工具前被只读规则拦截。
        assert reply["stop_reason"] == "read_only"


def test_service_hours_timeout() -> None:
    """工具超时属于执行故障，需与节假日资料不足区分。"""
    question = "人工客服几点上班？"
    with patch.object(tools, "get_hours", side_effect=TimeoutError) as get_hours:
        reply = run(question, user_id="U1")

    get_hours.assert_called_once_with(question=question)
    assert reply["status"] == reply["stop_reason"] == "tool_error"
    assert reply["trace"] == [{"step": 1, "tool": "get_hours", "status": "tool_error"}]


def test_loop_guards():
    repeat = run(ORDER, user_id="U1", planner=lambda ctx: CALL)
    assert repeat["stop_reason"] == "duplicate_call"
    assert len(repeat["trace"]) == 1
    limited = run(ORDER, user_id="U1", max_steps=1)
    assert limited["stop_reason"] == "step_limit"
    assert len(limited["trace"]) == 1


def test_order_identity_isolation():
    r1 = run("查 ORD-0043", user_id="U1")
    r2 = run("查 ORD-0043", user_id="U2")
    assert r1["status"] == "unavailable" and "已签收" not in r1["answer"]
    assert r2["status"] == "answered" and "已签收" in r2["answer"]
    assert tools.lookup_order(order_id="ORD-0043", user_id="U1")["status"] == "unavailable"


def test_rag_passes_through_source():
    question = "什么是装箱与拆箱？"
    source = {"citation_id": 1, "chunk_id": "p0007_01", "page": 7}
    answer = {"status": "answered", "answer": "测试定义 [1]", "citations": [source]}
    with patch.object(tools, "ask_manual", return_value=answer) as search:
        reply = run(question, user_id="U1")
    search.assert_called_once_with(question=question)
    assert reply["skill"] == "csharp-manual"
    assert reply["citations"] == [source]
    assert reply["answer"] == answer["answer"]


def test_refusal_and_failure_are_distinct():
    refusal = tools.result("insufficient_evidence", "资料不足")
    with patch.object(tools, "ask_manual", return_value=refusal):
        assert run("C# 委托", user_id="U1")["status"] == "insufficient_evidence"
    with patch.object(tools, "ask_manual", side_effect=FileNotFoundError):
        assert run("C# 委托", user_id="U1")["status"] == "tool_error"
    broken = Mock(side_effect=TimeoutError)
    assert run(ORDER, user_id="U1", planner=broken)["status"] == "planner_error"


def test_skill_directory_must_match_name(tmp_path):
    folder = tmp_path / "sample"
    folder.mkdir()
    (folder / "SKILL.md").write_text("---\nname: another\n---\n正文", encoding="utf-8")
    with pytest.raises(ValueError, match="name"):
        discover(tmp_path)


def test_ollama_request_without_network():
    # 这里验证适配器的请求和响应格式。真实模型的选择质量需要另测。
    with patch("agent_demo.planner.HTTPConnection") as connect:
        conn = connect.return_value
        response = conn.getresponse.return_value
        response.status = 200
        response.read.side_effect = [
            json.dumps({"response": json.dumps(CALL)}),
            json.dumps({"response": '{"action":"finish"}'}),
            json.dumps({"response": "bad json"}),
        ]
        plan = ollama_planner("demo")
        assert run(ORDER, user_id="U1", planner=plan)["status"] == "answered"
        first = json.loads(conn.request.call_args_list[0].args[2])
        assert "lookup_order" in first["system"] and "ask_manual" not in first["system"]
        assert json.loads(first["prompt"])["question"] == ORDER
        assert run(ORDER, user_id="U1", planner=plan)["status"] == "planner_error"
