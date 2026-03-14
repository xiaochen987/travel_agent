# -*- coding: utf-8 -*-
"""
Qwen3 模型测试 - 使用 DashScope API
不需要本地 GPU，通过阿里云 API 调用
"""
import os
from dotenv import load_dotenv
from dashscope import TextEmbedding, TextReRank

# 加载 .env 文件
load_dotenv()


class DashScopeQwenManager:
    """DashScope Qwen 模型管理器"""

    def __init__(self, api_key=None):
        """
        初始化 DashScope 客户端

        Args:
            api_key: DashScope API Key（如果不提供，从环境变量读取）
        """
        self.api_key = api_key or os.getenv("DASHSCOPE_API_KEY")
        if not self.api_key:
            raise ValueError(
                "请提供 DASHSCOPE_API_KEY！\n"
                "1. 访问 https://dashscope.console.aliyun.com/ 获取 API Key\n"
                "2. 设置环境变量: export DASHSCOPE_API_KEY=your-key\n"
                "   或直接传入: DashScopeQwenManager(api_key='your-key')"
            )

        # 设置 API Key
        import dashscope
        dashscope.api_key = self.api_key

        print(f"[OK] DashScope initialized")
        print(f"  API Key: {self.api_key[:10]}...{self.api_key[-4:]}")

    def generate_embedding(self, text, model="text-embedding-v3"):
        """
        生成文本的 embedding

        Args:
            text: 输入文本
            model: 模型名称（默认 text-embedding-v3）

        Returns:
            embedding (numpy array)
        """
        try:
            response = TextEmbedding.call(
                model=model,
                input=text,
                text_type="document"
            )

            if response.status_code == 200:
                embedding = response.output['embeddings'][0]['embedding']
                import numpy as np
                return np.array(embedding, dtype=np.float32)
            else:
                raise Exception(f"API Error: {response.message}")

        except Exception as e:
            print(f"[ERROR] Failed to generate embedding: {e}")
            raise

    def test_embedding(self):
        """测试 Embedding 模型"""
        print("\n" + "=" * 60)
        print("Testing DashScope Embedding Model")
        print("=" * 60)

        test_texts = [
            "日本京都旅游攻略",
            "The Great Wall of China",
            "Paris is the capital of France"
        ]

        for text in test_texts:
            print(f"\nText: {text}")
            try:
                embedding = self.generate_embedding(text)
                print(f"  Embedding shape: {embedding.shape}")
                print(f"  First 5 values: {embedding[:5]}")
                print(f"  Min/Max: {embedding.min():.4f} / {embedding.max():.4f}")
            except Exception as e:
                print(f"  Error: {e}")

        print("\n" + "=" * 60)

    def batch_generate_embeddings(self, texts, model="text-embedding-v4"):
        """
        批量生成 embedding

        Args:
            texts: 文本列表
            model: 模型名称

        Returns:
            embeddings (numpy array): shape (len(texts), embedding_dim)
        """
        try:
            response = TextEmbedding.call(
                model=model,
                input=texts,
                text_type="document"
            )

            if response.status_code == 200:
                embeddings = [
                    item['embedding']
                    for item in response.output['embeddings']
                ]
                import numpy as np
                return np.array(embeddings, dtype=np.float32)
            else:
                raise Exception(f"API Error: {response.message}")

        except Exception as e:
            print(f"[ERROR] Failed to generate embeddings: {e}")
            raise

    def test_batch_embedding(self):
        """测试批量 Embedding"""
        print("\n" + "=" * 60)
        print("Testing Batch Embedding")
        print("=" * 60)

        test_texts = [
            "日本京都旅游",
            "东京美食指南",
            "北海道滑雪攻略"
        ]

        print(f"\nInput texts: {len(test_texts)} items")
        for i, text in enumerate(test_texts, 1):
            print(f"  {i}. {text}")

        try:
            embeddings = self.batch_generate_embeddings(test_texts)
            print(f"\n[OK] Batch embeddings generated")
            print(f"  Shape: {embeddings.shape}")
            print(f"  First embedding preview: {embeddings[0][:5]}")

            # 计算相似度
            import numpy as np
            similarity = np.dot(embeddings[0], embeddings[1]) / (
                np.linalg.norm(embeddings[0]) * np.linalg.norm(embeddings[1])
            )
            print(f"\n  相似度示例:")
            print(f"    '{test_texts[0]}' vs '{test_texts[1]}': {similarity:.4f}")

        except Exception as e:
            print(f"  Error: {e}")

        print("\n" + "=" * 60)

    def rerank_documents(self, query, documents, model="qwen3-rerank", top_n=None):
        """
        使用 rerank 模型对文档进行重排序

        Args:
            query: 查询文本
            documents: 文档列表
            model: rerank 模型名称（默认 gte-rerank-v2）
            top_n: 返回前 N 个结果（默认返回所有）

        Returns:
            排序后的文档列表，包含索引、得分等信息
        """
        try:
            response = TextReRank.call(
                model=model,
                query=query,
                documents=documents,
                top_n=top_n
            )

            if response.status_code == 200:
                results = response.output['results']
                return results
            else:
                raise Exception(f"API Error: {response.message}")

        except Exception as e:
            print(f"[ERROR] Failed to rerank documents: {e}")
            raise

    def test_rerank(self):
        """测试 rerank 模型"""
        print("\n" + "=" * 60)
        print("Testing DashScope rerank Model")
        print("=" * 60)

        # 模拟一个旅游场景的查询和候选文档
        query = "京都有什么必去的景点？"

        documents = [
            "京都是日本古都，拥有众多历史悠久的寺庙和神社。",
            "东京塔是东京的标志性建筑，高333米，可以俯瞰整个城市。",
            "金阁寺（鹿苑寺）是京都最著名的景点之一，覆盖着金箔。",
            "清水寺是京都最古老的寺院，以其巨大的木制舞台而闻名。",
            "浅草寺是东京最古老的寺庙，供奉着圣观音菩萨。",
            "伏见稻荷大社以成千上万的朱红色鸟居而闻名，位于京都。",
            "大阪城是大阪的象征，是日本三大名城之一。",
            "岚山竹林是京都的自然景观，漫步在翠绿的竹林中非常惬意。"
        ]

        print(f"\n[QUERY] Query: {query}")
        print(f"[DOCS] Total documents: {len(documents)}")
        print("\n原始文档顺序:")
        for i, doc in enumerate(documents, 1):
            print(f"  {i}. {doc[:50]}...")

        try:
            # 使用 rerank 模型重排序
            results = self.rerank_documents(query, documents, top_n=5)

            print(f"\n[OK] rerank 完成，返回 Top {len(results)} 结果:")
            print("\n重新排序后的结果（按相关性得分）:")
            print("-" * 60)

            for idx, result in enumerate(results, 1):
                doc_idx = result['index']
                score = result['relevance_score']
                doc_text = documents[doc_idx]

                print(f"\n  {idx}. [得分: {score:.4f}]")
                print(f"     原始索引: {doc_idx + 1}")
                print(f"     内容: {doc_text}")

            print("\n" + "=" * 60)
            print("[TIP] rerank 模型说明:")
            print("  - 根据查询内容对文档进行智能重排序")
            print("  - relevance_score: 相关性得分，越高越相关")
            print("  - 可以显著提升搜索结果的质量")
            print("=" * 60)

        except Exception as e:
            print(f"\n[ERROR] rerank 测试失败: {e}")

        print("\n" + "=" * 60)


# ===== 使用示例 =====
if __name__ == "__main__":
    # export DASHSCOPE_API_KEY=your-key
    manager = DashScopeQwenManager()

    # 测试 1: 单个文本 Embedding
    print("\n" + "=" * 60)
    print("TEST 1: Single Text Embedding")
    print("=" * 60)
    manager.test_embedding()

    # 测试 2: 批量 Embedding
    print("\n" + "=" * 60)
    print("TEST 2: Batch Embedding")
    print("=" * 60)
    manager.test_batch_embedding()

    # 测试 3: rerank 模型
    print("\n" + "=" * 60)
    print("TEST 3: rerank Model")
    print("=" * 60)
    manager.test_rerank()

    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60)
    print("=" * 60)
