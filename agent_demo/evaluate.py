"""按用例核对选中的技能、工具调用顺序和结束状态。默认只跑不依赖索引的用例。"""

import argparse
import json
from pathlib import Path

from .agent import run
from .planner import ollama_planner, rule_plan


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--with-rag", action="store_true", help="同时使用本地 C# 手册索引")
    parser.add_argument("--model", help="指定本机 Ollama 模型，默认使用规则")
    args = parser.parse_args()
    planner = ollama_planner(args.model) if args.model else rule_plan
    total = passed = no_call = unexpected = 0
    lines = Path(__file__).with_name("cases.jsonl").read_text(encoding="utf-8").splitlines()
    for line in lines:
        if not line.strip():
            continue
        case = json.loads(line)
        if case["skill"] == "csharp-manual" and not args.with_rag:
            continue
        reply = run(case["question"], user_id="U1", planner=planner)
        actual = [event["tool"] for event in reply["trace"]]
        pages = [item["page"] for item in reply["citations"]]
        ok = (
            reply["skill"] == case["skill"]
            and reply["status"] == case["status"]
            and actual == case["calls"]
            and ("page" not in case or case["page"] in pages)
        )
        total += 1
        passed += int(ok)
        # 分母只含本不应该调用工具的请求，避免正常查询稀释误调用比例。
        if not case["calls"]:
            no_call += 1
            unexpected += int(bool(actual))
        print(case["id"], "PASS" if ok else "FAIL", reply["skill"], reply["status"], actual)
        if not ok:
            print("  期望", case, "实际页码", pages, "停止原因", reply["stop_reason"])
    print(f"决策器 {args.model or 'rules'}，用例通过 {passed}/{total}，误调用 {unexpected}/{no_call}")
    if not total or passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
