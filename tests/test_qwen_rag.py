"""Qwen RAG系统测试脚本"""
from pathlib import Path

# 添加项目路径
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from travel_agent.memory.qwen_rag import QwenHybridRAGMemory


def test_basic_retrieval():
    """测试基础检索功能"""
    print("=" * 60)
    print("测试1: 基础检索功能")
    print("=" * 60)

    # 初始化系统（使用小模型快速测试）
    rag = QwenHybridRAGMemory(
        embedding_model="Qwen/Qwen2.5-3B-Instruct",
        enable_rerank=False,  # 关闭reranker加快速度
    )

    # 测试查询
    query = "日本旅游签证需要什么材料？"
    print(f"\n查询: {query}\n")

    results = rag.retrieve(query, top_k=3)

    for i, hit in enumerate(results, 1):
        print(f"\n结果 {i}:")
        print(f"  来源: {hit.source}")
        print(f"  分数: {hit.score:.4f}")
        print(f"  内容: {hit.content[:150]}...")

    print("\n✓ 测试通过")


def test_reranker():
    """测试Reranker功能"""
    print("\n" + "=" * 60)
    print("测试2: Reranker重排序")
    print("=" * 60)

    # 启用reranker
    rag = QwenHybridRAGMemory(
        embedding_model="Qwen/Qwen2.5-3B-Instruct",
        reranker_model="Qwen/Qwen2.5-3B-Instruct",
        enable_rerank=True,
    )

    query = "欧洲旅游预算建议"
    print(f"\n查询: {query}\n")

    results = rag.retrieve(query, top_k=3)

    for i, hit in enumerate(results, 1):
        print(f"\n结果 {i} (Rerank分数: {hit.score:.4f}):")
        print(f"  来源: {hit.source}")
        print(f"  内容: {hit.content[:150]}...")

    print("\n✓ 测试通过")


def test_session_notes():
    """测试会话笔记功能"""
    print("\n" + "=" * 60)
    print("测试3: 会话笔记")
    print("=" * 60)

    rag = QwenHybridRAGMemory(
        embedding_model="Qwen/Qwen2.5-3B-Instruct",
        enable_rerank=False,
    )

    # 添加会话笔记
    notes = [
        "用户喜欢吃日式料理，特别是寿司和拉面",
        "用户计划下个月去东京旅行",
        "用户预算约20000元",
    ]

    for note in notes:
        rag.add_session_note(note)
        print(f"已添加笔记: {note}")

    # 检索会话信息
    print("\n查询: '用户喜欢什么食物？'\n")
    results = rag.retrieve("用户喜欢什么食物？", top_k=2)

    for i, hit in enumerate(results, 1):
        print(f"结果 {i}:")
        print(f"  来源: {hit.source}")
        print(f"  内容: {hit.content[:100]}...")

    print("\n✓ 测试通过")


def test_performance():
    """测试性能"""
    print("\n" + "=" * 60)
    print("测试4: 性能测试")
    print("=" * 60)

    import time

    rag = QwenHybridRAGMemory(
        embedding_model="Qwen/Qwen2.5-3B-Instruct",
        enable_rerank=False,
    )

    queries = [
        "日本签证",
        "欧洲旅游",
        "预算建议",
        "美食推荐",
        "交通方式",
    ]

    print("\n执行检索性能测试...\n")
    total_time = 0

    for query in queries:
        start = time.time()
        results = rag.retrieve(query, top_k=5)
        elapsed = time.time() - start
        total_time += elapsed

        print(f"查询 '{query}': {elapsed:.3f}秒 (返回{len(results)}条结果)")

    avg_time = total_time / len(queries)
    print(f"\n平均检索时间: {avg_time:.3f}秒")
    print("✓ 测试通过")


def test_cpu_mode():
    """测试CPU模式"""
    print("\n" + "=" * 60)
    print("测试5: CPU模式")
    print("=" * 60)

    import torch

    device = "cpu"
    print(f"\n使用设备: {device}")
    print(f"CUDA可用: {torch.cuda.is_available()}")

    rag = QwenHybridRAGMemory(
        embedding_model="Qwen/Qwen2.5-3B-Instruct",
        device=device,
        enable_rerank=False,
    )

    query = "旅游注意事项"
    print(f"\n查询: {query}\n")

    results = rag.retrieve(query, top_k=2)

    for i, hit in enumerate(results, 1):
        print(f"结果 {i}:")
        print(f"  来源: {hit.source}")
        print(f"  内容: {hit.content[:100]}...")

    print("\n✓ 测试通过")


def main():
    """运行所有测试"""
    print("\n🚀 Qwen RAG系统测试套件\n")

    tests = [
        test_basic_retrieval,
        test_session_notes,
        test_performance,
        test_cpu_mode,
        # test_reranker,  # Reranker测试耗时较长，可选
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            failed += 1
            print(f"\n❌ 测试失败: {e}")
            import traceback

            traceback.print_exc()

    # 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    print(f"通过: {passed}/{len(tests)}")
    print(f"失败: {failed}/{len(tests)}")

    if failed == 0:
        print("\n🎉 所有测试通过！")
    else:
        print(f"\n⚠️  有{failed}个测试失败，请检查错误信息")


if __name__ == "__main__":
    main()
