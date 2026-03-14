"""使用ModelScope的Qwen3-0.6B模型的简单示例"""
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from travel_agent.memory.qwen_rag import Qwen3HybridRAGMemory


def main():
    """演示如何使用ModelScope的Qwen3-0.6B模型"""

    print("=" * 60)
    print("Qwen3 RAG系统 - ModelScope 0.6B模型示例")
    print("=" * 60)

    # 初始化系统（使用ModelScope的0.6B模型）
    print("\n正在初始化RAG系统...")
    print("模型来源: ModelScope")
    print("模型大小: 0.6B (轻量级)")
    print("-" * 60)

    rag = Qwen3HybridRAGMemory(
        # 使用ModelScope的0.6B模型
        embedding_model="Qwen/Qwen3-Embedding-0.6B",
        reranker_model="Qwen/Qwen3-Reranker-0.6B",
        enable_rerank=True,
        use_modelscope=True,  # 从ModelScope加载
    )

    # 测试查询
    queries = [
        "日本旅游签证需要什么材料？",
        "欧洲旅行预算建议",
        "东京有什么必去的景点？",
    ]

    for query in queries:
        print(f"\n查询: {query}")
        print("-" * 60)

        results = rag.retrieve(query, top_k=3)

        if results:
            for i, hit in enumerate(results, 1):
                print(f"\n{i}. [{hit.source}] (分数: {hit.score:.3f})")
                content = hit.content[:150] + "..." if len(hit.content) > 150 else hit.content
                print(f"   {content}")
        else:
            print("   未找到相关结果")

        print("-" * 60)

    # 添加会话笔记
    print("\n添加会话笔记...")
    rag.add_session_note("用户计划下个月去日本旅行，预算约20000元")
    rag.add_session_note("用户喜欢吃日式料理，特别是寿司")

    # 检索会话信息
    print("\n查询: '用户想去哪里旅行？'")
    print("-" * 60)
    results = rag.retrieve("用户想去哪里旅行？", top_k=2)
    for i, hit in enumerate(results, 1):
        print(f"\n{i}. [{hit.source}] (分数: {hit.score:.3f})")
        print(f"   {hit.content}")

    print("\n" + "=" * 60)
    print("示例运行完成！")
    print("=" * 60)


if __name__ == "__main__":
    # 检查modelscope是否安装
    try:
        import modelscope
        print("✓ ModelScope已安装")
    except ImportError:
        print("⚠️  未安装modelscope，请先安装:")
        print("   pip install modelscope")
        print("\n或者设置 use_modelscope=False 使用HuggingFace")
        sys.exit(1)

    main()
