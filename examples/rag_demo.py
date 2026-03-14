"""
RAG 集成示例 - 展示如何在 LangGraph Agent 中使用不同类型的 RAG

支持三种 RAG 实现：
1. HybridRAGMemory - 基于关键词匹配（轻量级，无需额外依赖）
2. VectorRAGMemory - 基于向量嵌入（语义检索，需要嵌入模型）
3. LangChainRAGMemory - 基于 LangChain（功能完整，需要 LangChain 依赖）
"""
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from travel_agent.agent.langgraph_agent import LangGraphReActAgent
from travel_agent.config import load_yaml, CONFIG_DIR
from travel_agent.memory.hybrid_rag import HybridRAGMemory
from travel_agent.memory.vector_rag import VectorRAGMemory
from travel_agent.schemas import TaskContext
from travel_agent.tools.registry import ToolRegistry


def demo_hybrid_rag():
    """演示关键词匹配 RAG (默认实现)"""
    print("\n" + "="*60)
    print("📝 使用 HybridRAGMemory (关键词匹配)")
    print("="*60)

    # 创建记忆系统
    memory = HybridRAGMemory()

    # 测试检索
    query = "虹桥机场供需紧张如何处理"
    results = memory.retrieve(query, top_k=3)

    print(f"\n查询: {query}")
    print(f"\n检索到 {len(results)} 条相关内容:")
    for i, hit in enumerate(results, 1):
        print(f"\n{i}. [{hit.source}] (相关度: {hit.score:.2f})")
        print(f"   {hit.content[:100]}...")

    return memory


def demo_vector_rag_openai():
    """演示向量 RAG (使用 OpenAI embeddings)"""
    print("\n" + "="*60)
    print("🔮 使用 VectorRAGMemory (OpenAI embeddings)")
    print("="*60)

    try:
        # 创建记忆系统（使用 OpenAI embeddings）
        memory = VectorRAGMemory(
            embed_model="text-embedding-3-small",
            dimension=1536
        )

        # 测试检索
        query = "虹桥机场供需紧张如何处理"
        results = memory.retrieve(query, top_k=3)

        print(f"\n查询: {query}")
        print(f"\n检索到 {len(results)} 条相关内容:")
        for i, hit in enumerate(results, 1):
            print(f"\n{i}. [{hit.source}] (相似度: {hit.score:.4f})")
            print(f"   {hit.content[:100]}...")

        return memory

    except Exception as e:
        print(f"\n⚠️  OpenAI embeddings 不可用: {e}")
        print("提示: 请设置 OPENAI_API_KEY 环境变量")
        return None


def demo_vector_rag_local():
    """演示向量 RAG (使用本地模型)"""
    print("\n" + "="*60)
    print("🏠 使用 VectorRAGMemory (本地 sentence-transformers)")
    print("="*60)

    try:
        # 创建记忆系统（使用本地模型）
        memory = VectorRAGMemory(
            embed_model="paraphrase-multilingual-MiniLM-L12-v2",  # 支持中文
            dimension=384
        )

        # 测试检索
        query = "虹桥机场供需紧张如何处理"
        results = memory.retrieve(query, top_k=3)

        print(f"\n查询: {query}")
        print(f"\n检索到 {len(results)} 条相关内容:")
        for i, hit in enumerate(results, 1):
            print(f"\n{i}. [{hit.source}] (相似度: {hit.score:.4f})")
            print(f"   {hit.content[:100]}...")

        return memory

    except Exception as e:
        print(f"\n⚠️  本地模型不可用: {e}")
        print("提示: 请运行 pip install sentence-transformers")
        return None


def demo_agent_with_rag():
    """演示在 LangGraph Agent 中使用 RAG"""
    print("\n" + "="*60)
    print("🤖 LangGraph Agent + RAG 集成演示")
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

    # 选择 RAG 类型
    print("\n请选择 RAG 类型:")
    print("1. HybridRAGMemory (关键词匹配 - 无需额外依赖)")
    print("2. VectorRAGMemory (OpenAI embeddings - 需要 API key)")
    print("3. VectorRAGMemory (本地模型 - 需要 sentence-transformers)")

    choice = input("\n请输入选项 (1-3，默认 1): ").strip() or "1"

    if choice == "1":
        memory = HybridRAGMemory()
    elif choice == "2":
        memory = VectorRAGMemory(embed_model="text-embedding-3-small")
    elif choice == "3":
        memory = VectorRAGMemory(embed_model="paraphrase-multilingual-MiniLM-L12-v2")
    else:
        print("无效选项，使用默认的 HybridRAGMemory")
        memory = HybridRAGMemory()

    # 创建 Agent
    tools = ToolRegistry(memory=memory)
    agent = LangGraphReActAgent(
        tools=tools,
        memory=memory,
        max_steps=6,
        debug=True
    )

    # 运行
    print(f"\n📋 任务: {task.instruction}")
    print(f"📍 地点: {task.city} - {task.region}")
    print(f"📅 时间: {task.date} {task.hour}:00")

    result = agent.run(task)

    # 输出结果
    print("\n" + "="*60)
    print("📊 执行结果:")
    print("="*60)
    print(f"意图: {result.intent}")
    print(f"计划: {result.plan}")
    print(f"记忆检索: {len(result.memory_hits)} 条")
    print(f"执行步数: {len(result.steps)}")
    print(f"最终答案: {result.final_answer}")

    return result


def compare_rag_methods():
    """对比不同 RAG 方法的检索效果"""
    print("\n" + "="*60)
    print("🔍 对比不同 RAG 方法")
    print("="*60)

    test_queries = [
        "虹桥机场供需紧张如何处理",
        "取消率异常诊断",
        "恶劣天气下的应对策略",
    ]

    # 测试 HybridRAGMemory
    print("\n📝 HybridRAGMemory 检索结果:")
    print("-" * 60)
    hybrid_memory = HybridRAGMemory()

    for query in test_queries:
        results = hybrid_memory.retrieve(query, top_k=2)
        print(f"\n查询: {query}")
        for i, hit in enumerate(results, 1):
            print(f"  {i}. [{hit.source}] ({hit.score:.1f}) {hit.content[:50]}...")

    # 测试 VectorRAGMemory (如果可用)
    try:
        print("\n\n🔮 VectorRAGMemory 检索结果:")
        print("-" * 60)
        vector_memory = VectorRAGMemory(
            embed_model="paraphrase-multilingual-MiniLM-L12-v2"
        )

        for query in test_queries:
            results = vector_memory.retrieve(query, top_k=2)
            print(f"\n查询: {query}")
            for i, hit in enumerate(results, 1):
                print(f"  {i}. [{hit.source}] ({hit.score:.4f}) {hit.content[:50]}...")

    except Exception as e:
        print(f"\n⚠️  VectorRAGMemory 不可用: {e}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="RAG 集成演示")
    parser.add_argument(
        "--mode",
        choices=["hybrid", "vector-openai", "vector-local", "agent", "compare"],
        default="hybrid",
        help="演示模式"
    )

    args = parser.parse_args()

    if args.mode == "hybrid":
        demo_hybrid_rag()
    elif args.mode == "vector-openai":
        demo_vector_rag_openai()
    elif args.mode == "vector-local":
        demo_vector_rag_local()
    elif args.mode == "agent":
        demo_agent_with_rag()
    elif args.mode == "compare":
        compare_rag_methods()

    print("\n" + "="*60)
    print("✅ 演示完成！")
    print("="*60)
