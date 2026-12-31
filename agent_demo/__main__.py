"""从仓库根目录执行 python -m agent_demo。"""

import argparse
import json

from .agent import run
from .catalog import discover
from .planner import ollama_planner, rule_plan


def main() -> None:
    parser = argparse.ArgumentParser(description="只读 Agent 与 Skills 练习")
    parser.add_argument("question", nargs="?")
    parser.add_argument("--list", action="store_true", help="列出本项目的技能")
    parser.add_argument("--model", help="可选的本机 Ollama 模型名，默认使用规则")
    args = parser.parse_args()
    if args.list:
        for item in discover():
            print(item.name, item.description)
        return
    if not args.question:
        parser.error("请传入问题或使用 --list")

    planner = ollama_planner(args.model) if args.model else rule_plan
    reply = run(args.question, user_id="U1", planner=planner)
    print(json.dumps({"planner": args.model or "rules", **reply}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
