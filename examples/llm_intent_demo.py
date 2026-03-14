"""基于大模型的意图识别示例"""
from __future__ import annotations

import os
from pathlib import Path

# 添加项目路径到 sys.path
project_root = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(project_root / "src"))

from travel_agent.agent.llm_planner import (
    HybridTravelPlanner,
    TravelLLMPlanner,
)
from travel_agent.agent.travel_planner import TravelRuleBasedPlanner
from travel_agent.schemas import TaskContext


def compare_intent_recognition():
    """对比规则和 LLM 意图识别"""
    print("=" * 60)
    print("意图识别对比测试")
    print("=" * 60)

    # 测试用例
    test_cases = [
        {
            "instruction": "帮我规划京都5天4晚行程，包含景点和美食推荐",
            "destination": "京都",
            "duration_days": 5,
            "budget": 8000,
            "travelers": 1,
        },
        {
            "instruction": "我和爱人想去马尔代夫度蜜月，需要浪漫一些的推荐",
            "destination": "马尔代夫",
            "duration_days": 7,
            "budget": 20000,
            "travelers": 2,
        },
        {
            "instruction": "带孩子去成都玩5天，推荐一些适合3岁儿童的活动",
            "destination": "成都",
            "duration_days": 5,
            "budget": 10000,
            "travelers": 3,
        },
        {
            "instruction": "我一个人去巴黎旅行，有什么安全建议吗",
            "destination": "巴黎",
            "duration_days": 4,
            "budget": 12000,
            "travelers": 1,
        },
        {
            "instruction": "我想知道去冰岛玩一周大概需要多少钱",
            "destination": "冰岛",
            "duration_days": 7,
            "budget": 0,
            "travelers": 1,
        },
        {
            "instruction": "给我推荐三亚的海鲜大排档",
            "destination": "三亚",
            "duration_days": 3,
            "budget": 5000,
            "travelers": 2,
        },
    ]

    # 创建规划器
    rule_planner = TravelRuleBasedPlanner()
    print("\n📋 规则基意图识别：")
    print("-" * 60)

    for i, test in enumerate(test_cases, 1):
        task = TaskContext(**test)
        intent = rule_planner.infer_intent(task)
        print(f"{i}. [{test['instruction'][:30]}...]")
        print(f"   意图: {intent}\n")

    # LLM 规划器（需要 API Key）
    if os.getenv("OPENAI_API_KEY"):
        llm_planner = TravelLLMPlanner(
            provider="openai",
            model="gpt-4o-mini",
            temperature=0.0,
        )
        print("\n🤖 LLM 意图识别：")
        print("-" * 60)

        for i, test in enumerate(test_cases, 1):
            task = TaskContext(**test)
            try:
                intent = llm_planner.infer_intent(task)
                print(f"{i}. [{test['instruction'][:30]}...]")
                print(f"   意图: {intent}\n")
            except Exception as e:
                print(f"{i}. 调用失败: {e}\n")

        # 混合规划器
        print("\n🔀 混合意图识别（规则 + LLM）：")
        print("-" * 60)

        hybrid_planner = HybridTravelPlanner(llm_planner=llm_planner)
        for i, test in enumerate(test_cases, 1):
            task = TaskContext(**test)
            intent = hybrid_planner.infer_intent(task)
            print(f"{i}. [{test['instruction'][:30]}...]")
            print(f"   意图: {intent}\n")

    else:
        print("\n⚠️  未设置 OPENAI_API_KEY，跳过 LLM 测试")
        print("请在 .env 文件中设置 API Key 后再试")


def test_llm_plan_generation():
    """测试 LLM 计划生成"""
    print("\n" + "=" * 60)
    print("LLM 执行计划生成测试")
    print("=" * 60)

    if not os.getenv("OPENAI_API_KEY"):
        print("\n⚠️  未设置 OPENAI_API_KEY，跳过测试")
        return

    task = TaskContext(
        instruction="帮我规划京都5天4晚行程，包含景点、美食、住宿和预算建议",
        destination="京都",
        duration_days=5,
        budget=8000,
        travelers=1,
        travel_date="2025-04-01",
        preferences=["文化", "美食", "摄影"]
    )

    # 使用 LLM 生成计划
    llm_planner = TravelLLMPlanner(
        provider="openai",
        model="gpt-4o-mini",
        temperature=0.0,
    )

    print("\n📝 用户请求：")
    print(f"   {task.instruction}")
    print("\n🎯 识别意图：")
    intent = llm_planner.infer_intent(task)
    print(f"   {intent}")

    print("\n📋 生成的执行计划：")
    plan = llm_planner.build_plan(task)
    for i, step in enumerate(plan, 1):
        print(f"   {i}. {step}")


def test_llm_action_decision():
    """测试 LLM 动作决策"""
    print("\n" + "=" * 60)
    print("LLM 动作决策测试")
    print("=" * 60)

    if not os.getenv("OPENAI_API_KEY"):
        print("\n⚠️  未设置 OPENAI_API_KEY，跳过测试")
        return

    task = TaskContext(
        instruction="我想去三亚度假5天，预算10000元",
        destination="三亚",
        duration_days=5,
        budget=10000,
        travelers=2,
        preferences=["海滩", "美食"]
    )

    llm_planner = TravelLLMPlanner(
        provider="openai",
        model="gpt-4o-mini",
        temperature=0.0,
    )

    print("\n📝 用户请求：")
    print(f"   {task.instruction}")

    print("\n🎯 模拟执行过程：")
    history = []

    for step_index in range(5):
        print(f"\n--- 步骤 {step_index + 1} ---")
        action, action_input, thought = llm_planner.next_action(
            task,
            step_index,
            history
        )

        print(f"动作: {action}")
        print(f"思考: {thought}")
        print(f"参数: {action_input}")

        history.append({
            "action": action,
            "thought": thought,
            "action_input": action_input
        })

        if action == "finish":
            break


def main():
    """主函数"""
    # 加载环境变量
    from dotenv import load_dotenv

    env_file = Path(__file__).parent.parent / ".env"
    if env_file.exists():
        load_dotenv(env_file)
        print(f"✅ 已加载环境配置: {env_file}")
    else:
        print(f"⚠️  未找到 .env 文件，使用默认配置")

    try:
        # 运行对比测试
        compare_intent_recognition()

        # 运行计划生成测试
        test_llm_plan_generation()

        # 运行动作决策测试
        test_llm_action_decision()

    except KeyboardInterrupt:
        print("\n\n⏸️  测试中断")
    except Exception as e:
        print(f"\n\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
