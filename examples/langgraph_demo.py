"""
LangGraph Agent 使用示例

"""
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import json
from travel_agent.agent.react import CustomReActAgent, LangGraphReActAgent
from travel_agent.config import load_yaml, CONFIG_DIR
from travel_agent.memory.hybrid_rag import HybridRAGMemory
from travel_agent.schemas import TaskContext
from travel_agent.tools.registry import ToolRegistry


def demo_custom_agent():
    """演示原始的自定义 Agent"""
    print("\n" + "="*60)
    print("🔄 运行 CustomReActAgent (原始实现)")
    print("="*60)

    # 加载配置
    cfg = load_yaml(CONFIG_DIR / "agent.yaml")
    demo = cfg["demo_task"]

    # 创建任务
    task = TaskContext(
        instruction=demo["query"],
        city=demo["city"],
        region=demo["region"],
        date=demo["date"],
        hour=demo["hour"],
    )

    # 构建 Agent
    memory = HybridRAGMemory()
    tools = ToolRegistry(memory=memory)
    agent = CustomReActAgent(tools=tools, memory=memory)

    # 运行
    result = agent.run(task)

    # 输出结果
    print("\n📊 执行结果:")
    print(f"意图: {result.intent}")
    print(f"计划: {result.plan}")
    print(f"执行步数: {len(result.steps)}")
    print(f"最终答案: {result.final_answer}")

    return result


def demo_langgraph_agent():
    """演示新的 LangGraph Agent"""
    print("\n" + "="*60)
    print("🚀 运行 LangGraphReActAgent (LangGraph 实现)")
    print("="*60)

    # 加载配置
    cfg = load_yaml(CONFIG_DIR / "agent.yaml")
    demo = cfg["demo_task"]

    # 创建任务
    task = TaskContext(
        instruction=demo["query"],
        city=demo["city"],
        region=demo["region"],
        date=demo["date"],
        hour=demo["hour"],
    )

    # 构建 Agent
    memory = HybridRAGMemory()
    tools = ToolRegistry(memory=memory)
    agent = LangGraphReActAgent(
        tools=tools,
        memory=memory,
        max_steps=6,
        debug=False  # 设置为 True 可以看到每个节点的输出
    )

    # 运行
    result = agent.run(task)

    # 输出结果
    print("\n📊 执行结果:")
    print(f"意图: {result.intent}")
    print(f"计划: {result.plan}")
    print(f"执行步数: {len(result.steps)}")
    print(f"最终答案: {result.final_answer}")

    return result


def demo_langgraph_stream():
    """演示 LangGraph 流式输出"""
    print("\n" + "="*60)
    print("📡 运行 LangGraphReActAgent (流式模式)")
    print("="*60)

    # 加载配置
    cfg = load_yaml(CONFIG_DIR / "agent.yaml")
    demo = cfg["demo_task"]

    # 创建任务
    task = TaskContext(
        instruction=demo["query"],
        city=demo["city"],
        region=demo["region"],
        date=demo["date"],
        hour=demo["hour"],
    )

    # 构建 Agent
    agent = LangGraphReActAgent(
        memory=HybridRAGMemory(),
        tools=ToolRegistry(memory=HybridRAGMemory()),
        max_steps=6
    )

    # 流式执行
    print("\n🔄 实时执行过程:")
    for event in agent.stream(task):
        for node_name, node_output in event.items():
            print(f"\n  🔵 节点: {node_name}")
            if isinstance(node_output, dict):
                # 只打印关键信息
                if "intent" in node_output:
                    print(f"     意图: {node_output['intent']}")
                if "thought" in node_output and node_output["thought"]:
                    print(f"     思考: {node_output['thought']}")
                if "next_action" in node_output and node_output["next_action"]:
                    print(f"     动作: {node_output['next_action']}")
                if "reflection" in node_output and node_output["reflection"]:
                    print(f"     反思: {node_output['reflection']}")
                if "final_answer" in node_output and node_output["final_answer"]:
                    print(f"     ✅ 最终答案: {node_output['final_answer']}")


def demo_graph_visualization():
    """演示图可视化"""
    print("\n" + "="*60)
    print("🎨 生成 LangGraph 可视化")
    print("="*60)

    agent = LangGraphReActAgent(
        memory=HybridRAGMemory(),
        tools=ToolRegistry(memory=HybridRAGMemory()),
    )

    # 获取图统计信息
    stats = agent.get_graph_stats()
    print(f"\n📈 图统计信息:")
    print(json.dumps(stats, indent=2, ensure_ascii=False))

    # 生成可视化（会保存到文件）
    try:
        output_path = Path(__file__).parent.parent / "outputs" / "langgraph_graph.png"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        agent.visualize(str(output_path))
        print(f"\n✅ 图已保存到: {output_path}")
    except Exception as e:
        print(f"\n⚠️  无法生成图片（可能需要安装额外依赖）: {e}")


def compare_agents():
    """对比两个 Agent 的输出"""
    print("\n" + "="*60)
    print("🔍 对比 CustomReActAgent vs LangGraphReActAgent")
    print("="*60)

    # 加载配置
    cfg = load_yaml(CONFIG_DIR / "agent.yaml")
    demo = cfg["demo_task"]

    task = TaskContext(
        instruction=demo["query"],
        city=demo["city"],
        region=demo["region"],
        date=demo["date"],
        hour=demo["hour"],
    )

    # 创建两个 Agent
    memory = HybridRAGMemory()
    tools = ToolRegistry(memory=memory)

    custom_agent = CustomReActAgent(tools=tools, memory=memory)
    langgraph_agent = LangGraphReActAgent(tools=tools, memory=memory)

    # 运行对比
    custom_result = custom_agent.run(task)
    langgraph_result = langgraph_agent.run(task)

    # 对比结果
    print("\n📊 对比结果:")
    print(f"\nCustomReActAgent:")
    print(f"  - 步数: {len(custom_result.steps)}")
    print(f"  - 状态: {custom_result.status}")
    print(f"  - 答案长度: {len(custom_result.final_answer)} 字符")

    print(f"\nLangGraphReActAgent:")
    print(f"  - 步数: {len(langgraph_result.steps)}")
    print(f"  - 状态: {langgraph_result.status}")
    print(f"  - 答案长度: {len(langgraph_result.final_answer)} 字符")

    # 检查答案是否一致
    if custom_result.final_answer == langgraph_result.final_answer:
        print("\n✅ 两个 Agent 的输出完全一致！")
    else:
        print("\n⚠️  两个 Agent 的输出存在差异（这是正常的，因为实现细节可能不同）")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="LangGraph Agent 演示")
    parser.add_argument(
        "--mode",
        choices=["custom", "langgraph", "stream", "visualize", "compare", "all"],
        default="langgraph",
        help="运行模式"
    )

    args = parser.parse_args()

    if args.mode == "custom":
        demo_custom_agent()
    elif args.mode == "langgraph":
        demo_langgraph_agent()
    elif args.mode == "stream":
        demo_langgraph_stream()
    elif args.mode == "visualize":
        demo_graph_visualization()
    elif args.mode == "compare":
        compare_agents()
    elif args.mode == "all":
        demo_custom_agent()
        demo_langgraph_agent()
        demo_langgraph_stream()
        demo_graph_visualization()
        compare_agents()

    print("\n" + "="*60)
    print("✅ 演示完成！")
    print("="*60)
