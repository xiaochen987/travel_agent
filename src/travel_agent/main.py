from __future__ import annotations

import argparse
import json

from travel_agent.agent.react import CustomReActAgent
from travel_agent.config import CONFIG_DIR, DATA_DIR, load_yaml
from travel_agent.eval.travel_evaluator import TravelAgentEvaluator
from travel_agent.memory.hybrid_rag import HybridRAGMemory
from travel_agent.schemas import TaskContext
from travel_agent.tools.registry import ToolRegistry


def build_agent() -> CustomReActAgent:
    memory = HybridRAGMemory()
    tools = ToolRegistry(memory=memory)
    return CustomReActAgent(tools=tools, memory=memory)


def run_demo() -> None:
    cfg = load_yaml(CONFIG_DIR / "travel_agent.yaml")
    demo = cfg["demo_task"]
    task = TaskContext(
        instruction=demo["query"],
        destination=demo["destination"],
        duration_days=demo["duration_days"],
        budget=demo["budget"],
        travelers=demo["travelers"],
        travel_date=demo["travel_date"],
        preferences=demo["preferences"],
    )
    result = build_agent().run(task)
    print(json.dumps(result.model_dump(), ensure_ascii=False, indent=2))


def evaluate() -> None:
    print(json.dumps(TravelAgentEvaluator().evaluate(DATA_DIR / "tasks" / "travel_tasks.jsonl"), ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Travel planning agent")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("run-demo")
    subparsers.add_parser("evaluate")

    args = parser.parse_args()
    if args.command == "run-demo":
        run_demo()
    elif args.command == "evaluate":
        evaluate()


if __name__ == "__main__":
    main()
