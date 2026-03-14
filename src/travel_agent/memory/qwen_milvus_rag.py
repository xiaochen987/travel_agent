from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

from travel_agent.memory.milvus_client import MilvusClient
from travel_agent.schemas import MemoryHit


class QwenMilvusRAG:
    """
    完整的 Qwen + Milvus RAG 系统
    
    架构：
    1. Qwen3-Embedding: 生成向量
    2. Milvus: 向量存储和检索
    3. Qwen3-Reranker: 结果重排序
    
    使用示例：
        rag = QwenMilvusRAG(use_milvus_lite=True)
        rag.build_index("data/knowledge")  # 构建索引
        results = rag.retrieve("日本京都旅游")  # 检索
    """

    def __init__(
        self,
        # Milvus 配置
        collection_name: str = "travel_knowledge",
        dimension: int = 1024,
        use_milvus_lite: bool = True,  # 推荐：本地文件模式
        milvus_host: str = "localhost",
        milvus_port: int = 19530,
        milvus_db_path: str | None = None,
        
        # Qwen 配置
        embedding_model: str = "text-embedding-v3",
        reranker_model: str = "gte-reranker",
        dashscope_api_key: str | None = None,
        
        # 检索配置
        retrieve_k: int = 20,
        top_k: int = 5,
        use_rerank: bool = True,
    ):
        """初始化"""
        
        # 初始化 Milvus
        self.milvus = MilvusClient(
            collection_name=collection_name,
            dimension=dimension,
            use_milvus_lite=use_milvus_lite,
            host=milvus_host,
            port=milvus_port,
            db_path=milvus_db_path,
        )
        
        # 初始化 Qwen 模型
        self._init_qwen_models(
            embedding_model,
            reranker_model,
            dashscope_api_key
        )
        
        # 配置
        self.retrieve_k = retrieve_k
        self.top_k = top_k
        self.use_rerank = use_rerank
        self.dimension = dimension

    def _init_qwen_models(
        self,
        embedding_model: str,
        reranker_model: str,
        api_key: str | None,
    ):
        """初始化 Qwen 模型"""
        
        # 设置 API Key
        if api_key:
            import dashscope
            dashscope.api_key = api_key
        
        # 导入 DashScope
        try:
            import dashscope
            self.embedding_client = dashscope.TextEmbedding
            self.reranker_client = dashscope.TextRerank
            self.embedding_model = embedding_model
            self.reranker_model = reranker_model
            print(f"✅ Qwen 模型初始化成功")
        except ImportError:
            raise ImportError("请安装 DashScope: pip install dashscope")

    def build_index(self, base_dir: Path | None = None):
        """构建 Milvus 索引"""
        
        from travel_agent.config import DATA_DIR
        
        base_dir = base_dir or (DATA_DIR / "knowledge")
        
        sources = {
            "destinations": "destinations.json",
            "visa_policies": "visa_policies.json",
            "travel_tips": "travel_tips.json",
            "travel_cases": "travel_cases.json",
        }
        
        all_docs = []
        for source_name, filename in sources.items():
            filepath = base_dir / filename
            if filepath.exists():
                with filepath.open("r", encoding="utf-8") as f:
                    items = json.load(f)
                    for item in items:
                        all_docs.append({
                            "source": source_name,
                            "item_id": item["id"],
                            "title": item.get("title", ""),
                            "content": item["content"],
                        })
        
        if not all_docs:
            print("⚠️  没有找到文档")
            return
        
        print(f"📚 准备索引 {len(all_docs)} 个文档...")
        
        # 批量生成 embedding
        batch_size = 25
        for i in range(0, len(all_docs), batch_size):
            batch = all_docs[i:i + batch_size]
            texts = [f"{doc['title']} {doc['content']}" for doc in batch]
            
            print(f"🔄 处理 {i+1}-{min(i+batch_size, len(all_docs))}/{len(all_docs)}")
            
            # 生成 embedding
            embeddings = self._embed_batch(texts)
            
            # 插入 Milvus
            for doc, embedding in zip(batch, embeddings):
                doc_id = f"{doc['source']}_{doc['item_id']}"
                self.milvus.insert(
                    doc_id=doc_id,
                    source=doc["source"],
                    item_id=str(doc["item_id"]),
                    content=doc["content"],
                    embedding=embedding.tolist(),
                )
        
        print(f"✅ 索引构建完成！共 {self.milvus.count()} 个文档")

    def _embed_batch(self, texts: list[str]) -> list[np.ndarray]:
        """批量生成 embedding"""
        embeddings = []
        
        batch_size = 25
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            
            try:
                response = self.embedding_client.call(
                    model=self.embedding_model,
                    input=batch,
                    text_type="document"
                )
                
                if response.status_code == 200:
                    for item in response.output["embeddings"]:
                        embeddings.append(np.array(item["embedding"], dtype=np.float32))
                else:
                    print(f"⚠️  API 错误: {response.message}")
                    for _ in batch:
                        embeddings.append(np.zeros(self.dimension, dtype=np.float32))
                        
            except Exception as e:
                print(f"❌ Embedding 失败: {e}")
                for _ in batch:
                    embeddings.append(np.zeros(self.dimension, dtype=np.float32))
        
        return embeddings

    def retrieve(
        self,
        query: str,
        top_k: int | None = None,
        source_filter: str | None = None,
    ) -> list[MemoryHit]:
        """
        检索相关文档
        
        Args:
            query: 查询文本
            top_k: 返回结果数量
            source_filter: 过滤来源（如 "destinations"）
        
        Returns:
            检索结果列表
        """
        
        top_k = top_k or self.top_k
        
        # 1. 生成查询向量
        query_embedding = self._embed_batch([query])[0]
        
        # 2. Milvus 向量检索
        expr = f"source == '{source_filter}'" if source_filter else None
        milvus_results = self.milvus.search(
            query_embedding=query_embedding.tolist(),
            top_k=self.retrieve_k,
            expr=expr,
        )
        
        # 3. Rerank（可选）
        if self.use_rerank and len(milvus_results) > top_k:
            final_results = self._rerank(query, milvus_results, top_k)
        else:
            final_results = milvus_results[:top_k]
        
        # 4. 转换为 MemoryHit
        results = []
        for result in final_results:
            results.append(
                MemoryHit(
                    source=result["source"],
                    item_id=result["item_id"],
                    score=result["score"],
                    content=result["content"],
                )
            )
        
        return results

    def _rerank(
        self,
        query: str,
        docs: list[dict],
        top_k: int,
    ) -> list[dict]:
        """使用 Qwen Reranker 重排序"""
        
        if not docs:
            return []
        
        # 准备文档文本
        doc_texts = [doc["content"] for doc in docs]
        
        try:
            response = self.reranker_client.call(
                model=self.reranker_model,
                query=query,
                documents=doc_texts,
                top_n=top_k
            )
            
            if response.status_code == 200:
                # 根据重排序结果重新排列
                reranked = []
                for result in response.output["results"]:
                    idx = result["index"]
                    score = result["relevance_score"]
                    doc = docs[idx].copy()
                    doc["score"] = score
                    reranked.append(doc)
                return reranked
            else:
                print(f"⚠️  Rerank 失败: {response.message}")
                return docs[:top_k]
                
        except Exception as e:
            print(f"❌ Rerank 错误: {e}")
            return docs[:top_k]

    def add_document(
        self,
        source: str,
        item_id: str,
        content: str,
    ):
        """动态添加文档"""
        
        # 生成 embedding
        embedding = self._embed_batch([content])[0]
        
        # 插入 Milvus
        doc_id = f"{source}_{item_id}"
        self.milvus.insert(
            doc_id=doc_id,
            source=source,
            item_id=item_id,
            content=content,
            embedding=embedding.tolist(),
        )
        print(f"✅ 文档已添加: {doc_id}")

    def add_session_note(self, note: str) -> None:
        """添加会话笔记"""
        import uuid
        
        doc_id = f"session_{uuid.uuid4().hex}"
        self.add_document(
            source="session_notes",
            item_id=doc_id,
            content=note,
        )