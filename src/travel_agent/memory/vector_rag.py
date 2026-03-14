"""基于向量数据库的 RAG 记忆系统"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np


class VectorRAGMemory:
    """
    使用向量嵌入进行语义检索的 RAG 记忆系统

    支持多种嵌入后端：
    - OpenAI embeddings
    - 本地模型 (sentence-transformers)
    - LangChain embeddings
    """

    def __init__(
        self,
        embed_model: str = "text-embedding-3-small",  # 或本地模型路径
        base_dir: Path | None = None,
        dimension: int = 1536,
    ):
        """
        初始化向量 RAG 记忆

        Args:
            embed_model: 嵌入模型名称或路径
            base_dir: 知识库目录
            dimension: 向量维度
        """
        from travel_agent.config import DATA_DIR

        self.base_dir = base_dir or DATA_DIR / "knowledge"
        self.embed_model = embed_model
        self.dimension = dimension
        self.embeddings = {}
        self.documents = {}

        # 加载知识库
        self._load_knowledge()

    def _load_knowledge(self):
        """加载并编码知识库"""
        import json

        sources = {
            "business_rules": "business_rules.json",
            "historical_cases": "historical_cases.json",
            "metric_definitions": "metric_definitions.json",
        }

        all_docs = []
        for source, filename in sources.items():
            filepath = self.base_dir / filename
            if filepath.exists():
                with filepath.open("r", encoding="utf-8") as f:
                    items = json.load(f)
                    for item in items:
                        doc_id = f"{source}_{item['id']}"
                        text = f"{item['title']} {item['content']}"
                        self.documents[doc_id] = {
                            "text": text,
                            "source": source,
                            "item_id": item["id"],
                            "content": item["content"],
                        }
                        all_docs.append((doc_id, text))

        # 批量编码
        if all_docs:
            print(f"正在编码 {len(all_docs)} 个文档...")
            doc_ids, texts = zip(*all_docs)
            embeddings = self._embed_batch(list(texts))
            for doc_id, embedding in zip(doc_ids, embeddings):
                self.embeddings[doc_id] = embedding

    def _embed_batch(self, texts: list[str]) -> list[np.ndarray]:
        """
        批量生成文本嵌入

        可替换为不同的嵌入后端：
        - OpenAI API
        - sentence-transformers (本地)
        - LangChain embeddings
        """
        # 方案 1: 使用 OpenAI embeddings (需要 API key)
        try:
            from openai import OpenAI

            client = OpenAI()
            response = client.embeddings.create(
                model=self.embed_model, input=texts
            )
            return [np.array(data.embedding, dtype=np.float32) for data in response.data]
        except Exception as e:
            print(f"OpenAI embeddings 失败: {e}")

        # 方案 2: 使用 sentence-transformers (本地)
        try:
            from sentence_transformers import SentenceTransformer

            model = SentenceTransformer(self.embed_model)
            embeddings = model.encode(texts, show_progress_bar=True)
            return [np.array(emb, dtype=np.float32) for emb in embeddings]
        except Exception as e:
            print(f"sentence-transformers 失败: {e}")

        # 方案 3: 降级到简单 TF-IDF
        print("使用 TF-IDF 降级方案")
        from sklearn.feature_extraction.text import TfidfVectorizer

        vectorizer = TfidfVectorizer(max_features=self.dimension)
        tfidf_matrix = vectorizer.fit_transform(texts)
        return [np.array(tfidf_matrix[i].toarray()[0], dtype=np.float32) for i in range(len(texts))]

    def retrieve(
        self, query: str, top_k: int = 5
    ) -> list[dict[str, Any]]:
        """
        检索相关文档

        Args:
            query: 查询文本
            top_k: 返回结果数量

        Returns:
            检索结果列表，按相关性排序
        """
        from travel_agent.schemas import MemoryHit

        # 编码查询
        query_embedding = self._embed_batch([query])[0]

        # 计算相似度
        scores = {}
        for doc_id, doc_embedding in self.embeddings.items():
            # 使用余弦相似度
            score = float(
                np.dot(query_embedding, doc_embedding)
                / (np.linalg.norm(query_embedding) * np.linalg.norm(doc_embedding))
            )
            scores[doc_id] = score

        # 排序并返回 top-k
        sorted_docs = sorted(scores.items(), key=lambda x: x[1], reverse=True)[
            :top_k
        ]

        results = []
        for doc_id, score in sorted_docs:
            doc = self.documents[doc_id]
            results.append(
                MemoryHit(
                    source=doc["source"],
                    item_id=doc["item_id"],
                    score=score,
                    content=doc["content"],
                )
            )

        return results

    def add_session_note(self, note: str) -> None:
        """添加会话笔记（实时编码）"""
        import uuid

        doc_id = f"session_{uuid.uuid4().hex}"
        self.documents[doc_id] = {
            "text": note,
            "source": "session_notes",
            "item_id": doc_id,
            "content": note,
        }
        self.embeddings[doc_id] = self._embed_batch([note])[0]
