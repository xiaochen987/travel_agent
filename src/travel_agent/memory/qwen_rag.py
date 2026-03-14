"""使用Qwen3 Embedding和Reranker的增强版RAG系统

支持从HuggingFace或ModelScope加载Qwen3官方模型
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from travel_agent.config import DATA_DIR
from travel_agent.schemas import MemoryHit


class Qwen3EmbeddingModel:
    """
    Qwen3-Embedding模型封装

    ModelScope官方模型：
    - Qwen/Qwen3-Embedding-8B (生产推荐)
    - Qwen/Qwen3-Embedding-0.6B (轻量版)

    HuggingFace官方模型：
    - Qwen/Qwen3-Embedding-8B
    - Qwen/Qwen3-Embedding-0.6B-GGUF

    ModelScope文档: https://www.modelscope.cn/models/Qwen/Qwen3-Embedding-8B
    """

    def __init__(
        self,
        model_name: str = "Qwen/Qwen3-Embedding-0.6B",
        device: str = "cuda" if torch.cuda.is_available() else "cpu",
        max_length: int = 512,
        use_modelscope: bool = True,
    ):
        """
        初始化Qwen3-Embedding模型

        Args:
            model_name: 模型名称（支持ModelScope或HuggingFace格式）
            device: 运行设备（cuda/cpu）
            max_length: 最大序列长度
            use_modelscope: 是否使用ModelScope（默认True）
        """
        self.model_name = model_name
        self.device = device
        self.max_length = max_length
        self.use_modelscope = use_modelscope
        self.tokenizer = None
        self.model = None

    def load_model(self):
        """延迟加载模型"""
        if self.model is None:
            print(f"正在从{'ModelScope' if self.use_modelscope else 'HuggingFace'}加载Qwen3-Embedding模型: {self.model_name}")

            if self.use_modelscope:
                # 从ModelScope加载
                try:
                    from modelscope import AutoTokenizer as ScopeAutoTokenizer
                    from modelscope import AutoModel as ScopeAutoModel

                    self.tokenizer = ScopeAutoTokenizer.from_pretrained(
                        self.model_name, trust_remote_code=True
                    )
                    self.model = ScopeAutoModel.from_pretrained(
                        self.model_name,
                        device_map=self.device,
                        torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                        trust_remote_code=True,
                    )
                except ImportError:
                    print("未安装modelscope，正在尝试使用HuggingFace...")
                    self.use_modelscope = False
                    self.tokenizer = AutoTokenizer.from_pretrained(
                        self.model_name, trust_remote_code=True
                    )
                    self.model = AutoModelForSequenceClassification.from_pretrained(
                        self.model_name,
                        device_map=self.device,
                        torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                        trust_remote_code=True,
                    )
            else:
                # 从HuggingFace加载
                self.tokenizer = AutoTokenizer.from_pretrained(
                    self.model_name, trust_remote_code=True
                )
                self.model = AutoModelForSequenceClassification.from_pretrained(
                    self.model_name,
                    device_map=self.device,
                    torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                    trust_remote_code=True,
                )

            self.model.eval()
            print("模型加载完成")

    def get_embedding(self, text: str) -> np.ndarray:
        """获取单个文本的embedding"""
        return self.get_embeddings([text])[0]

    def get_embeddings(self, texts: list[str]) -> list[np.ndarray]:
        """
        批量获取embeddings

        使用Qwen3-Embedding模型的官方API
        """
        self.load_model()

        embeddings = []
        with torch.no_grad():
            for text in texts:
                inputs = self.tokenizer(
                    text,
                    return_tensors="pt",
                    padding=True,
                    truncation=True,
                    max_length=self.max_length,
                ).to(self.device)

                # 获取模型输出
                outputs = self.model(**inputs, output_hidden_states=True)

                # 使用Qwen3-Embedding推荐的池化方式
                # 参考: https://huggingface.co/Qwen/Qwen3-Embedding-8B
                hidden_states = outputs.hidden_states[-1]  # 最后一层隐藏状态

                # 使用CLS token的表示（第一个token）
                # 或者使用平均池化，根据模型具体实现选择
                embedding = hidden_states[:, 0, :].squeeze().cpu().numpy()
                embeddings.append(embedding.astype(np.float32))

        return embeddings


class Qwen3Reranker:
    """
    Qwen3-Reranker模型封装

    ModelScope官方模型：
    - Qwen/Qwen3-Reranker-8B (生产推荐)
    - Qwen/Qwen3-Reranker-0.6B (轻量版)

    HuggingFace官方模型：
    - Qwen/Qwen3-Reranker-8B

    ModelScope文档: https://www.modelscope.cn/models/Qwen/Qwen3-Reranker-8B
    """

    def __init__(
        self,
        model_name: str = "Qwen/Qwen3-Reranker-0.6B",
        device: str = "cuda" if torch.cuda.is_available() else "cpu",
        use_modelscope: bool = True,
    ):
        """
        初始化Qwen3-Reranker模型

        Args:
            model_name: 模型名称（支持ModelScope或HuggingFace格式）
            device: 运行设备（cuda/cpu）
            use_modelscope: 是否使用ModelScope（默认True）
        """
        self.model_name = model_name
        self.device = device
        self.use_modelscope = use_modelscope
        self.tokenizer = None
        self.model = None

    def load_model(self):
        """延迟加载模型"""
        if self.model is None:
            print(f"正在从{'ModelScope' if self.use_modelscope else 'HuggingFace'}加载Qwen3-Reranker模型: {self.model_name}")

            if self.use_modelscope:
                # 从ModelScope加载
                try:
                    from modelscope import AutoTokenizer as ScopeAutoTokenizer
                    from modelscope import AutoModelForSequenceClassification as ScopeAutoModel

                    self.tokenizer = ScopeAutoTokenizer.from_pretrained(
                        self.model_name, trust_remote_code=True
                    )
                    self.model = ScopeAutoModel.from_pretrained(
                        self.model_name,
                        device_map=self.device,
                        torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                        trust_remote_code=True,
                    )
                except ImportError:
                    print("未安装modelscope，正在尝试使用HuggingFace...")
                    self.use_modelscope = False
                    self.tokenizer = AutoTokenizer.from_pretrained(
                        self.model_name, trust_remote_code=True
                    )
                    self.model = AutoModelForSequenceClassification.from_pretrained(
                        self.model_name,
                        device_map=self.device,
                        torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                        trust_remote_code=True,
                    )
            else:
                # 从HuggingFace加载
                self.tokenizer = AutoTokenizer.from_pretrained(
                    self.model_name, trust_remote_code=True
                )
                self.model = AutoModelForSequenceClassification.from_pretrained(
                    self.model_name,
                    device_map=self.device,
                    torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                    trust_remote_code=True,
                )

            self.model.eval()
            print("Reranker模型加载完成")

    def rerank(
        self,
        query: str,
        documents: list[dict[str, Any]],
        top_k: int = 5,
    ) -> list[dict[str, Any]]:
        """
        对检索结果进行重排序

        使用Qwen3-Reranker模型计算query-document的相关性分数

        Args:
            query: 查询文本
            documents: 检索到的文档列表
            top_k: 返回的文档数量

        Returns:
            重排序后的文档列表
        """
        if not documents:
            return []

        self.load_model()

        # 为每个文档计算相关性得分
        scored_docs = []
        for doc in documents:
            # 构造query-document对
            # Qwen3-Reranker期望的输入格式
            inputs = self.tokenizer(
                query,
                doc.get('content', ''),
                return_tensors="pt",
                padding=True,
                truncation=True,
                max_length=512,
            ).to(self.device)

            # 获取相关性分数
            with torch.no_grad():
                outputs = self.model(**inputs)
                # 使用logits作为相关性分数
                logits = outputs.logits
                # 对于分类模型，取合适的logit
                if logits.dim() > 1:
                    score = float(logits[0, 1])  # 假设是二分类，取正类的logit
                else:
                    score = float(logits[0])

                # 使用sigmoid转换为概率
                import torch
                score = float(torch.sigmoid(torch.tensor(score)))

            scored_docs.append({**doc, "rerank_score": score})

        # 按rerank分数排序
        scored_docs.sort(key=lambda x: x["rerank_score"], reverse=True)
        return scored_docs[:top_k]


class Qwen3HybridRAGMemory:
    """
    结合Qwen3-Embedding和Qwen3-Reranker的混合RAG系统

    检索流程：
    1. 关键词检索（快速）
    2. 向量检索（语义）
    3. 合并去重
    4. Reranker重排序（精准）

    使用官方Qwen3模型（从ModelScope加载）：
    - Embedding: Qwen/Qwen3-Embedding-0.6B
    - Reranker: Qwen/Qwen3-Reranker-0.6B
    """

    def __init__(
        self,
        embedding_model: str = "Qwen/Qwen3-Embedding-0.6B",
        reranker_model: str = "Qwen/Qwen3-Reranker-0.6B",
        base_dir: Path | None = None,
        device: str = "cuda" if torch.cuda.is_available() else "cpu",
        enable_rerank: bool = True,
        use_modelscope: bool = True,
    ):
        """
        初始化Qwen3混合RAG系统

        Args:
            embedding_model: Qwen3-Embedding模型名称（默认使用ModelScope的0.6B）
            reranker_model: Qwen3-Reranker模型名称（默认使用ModelScope的0.6B）
            base_dir: 知识库目录
            device: 运行设备（cuda/cpu）
            enable_rerank: 是否启用reranker
            use_modelscope: 是否从ModelScope加载模型（默认True）
        """
        self.base_dir = base_dir or DATA_DIR / "knowledge"
        self.device = device
        self.enable_rerank = enable_rerank
        self.use_modelscope = use_modelscope

        # 初始化模型
        self.embedding_model = Qwen3EmbeddingModel(
            model_name=embedding_model,
            device=device,
            use_modelscope=use_modelscope
        )
        self.reranker = (
            Qwen3Reranker(
                model_name=reranker_model,
                device=device,
                use_modelscope=use_modelscope
            )
            if enable_rerank
            else None
        )

        # 数据存储
        self.sources = {}
        self.embeddings = {}
        self.documents = {}
        self.session_notes: list[str] = []

        # 加载知识库
        self._load_knowledge()

    def _load_knowledge(self):
        """加载知识库"""
        sources = {
            "destinations": "destinations.json",
            "visa_policies": "visa_policies.json",
            "travel_tips": "travel_tips.json",
            "travel_cases": "travel_cases.json",
        }

        all_docs = []
        for source, filename in sources.items():
            filepath = self.base_dir / filename
            if filepath.exists():
                with filepath.open("r", encoding="utf-8") as f:
                    items = json.load(f)
                    self.sources[source] = items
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

        # 生成embeddings
        if all_docs:
            print(f"正在生成 {len(all_docs)} 个文档的embeddings...")
            doc_ids, texts = zip(*all_docs)
            embeddings = self.embedding_model.get_embeddings(list(texts))
            for doc_id, embedding in zip(doc_ids, embeddings):
                self.embeddings[doc_id] = embedding

    def _keyword_search(self, query: str, top_k: int = 10) -> list[MemoryHit]:
        """关键词检索"""
        tokens = self._tokenize(query)
        hits: list[MemoryHit] = []

        for source, items in self.sources.items():
            for item in items:
                content = f"{item['title']} {item['content']}"
                score = self._score(tokens, content.lower())
                if score > 0:
                    hits.append(
                        MemoryHit(
                            source=source,
                            item_id=item["id"],
                            score=score,
                            content=item["content"],
                        )
                    )

        return sorted(hits, key=lambda x: x.score, reverse=True)[:top_k]

    def _vector_search(self, query: str, top_k: int = 10) -> list[MemoryHit]:
        """向量检索"""
        query_embedding = self.embedding_model.get_embedding(query)

        scores = {}
        for doc_id, doc_embedding in self.embeddings.items():
            # 余弦相似度
            score = float(
                np.dot(query_embedding, doc_embedding)
                / (np.linalg.norm(query_embedding) * np.linalg.norm(doc_embedding))
            )
            scores[doc_id] = score

        # 排序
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

    def retrieve(self, query: str, top_k: int = 5) -> list[MemoryHit]:
        """
        混合检索：关键词 + 向量 + Reranker

        Args:
            query: 查询文本
            top_k: 返回结果数量

        Returns:
            检索结果列表
        """
        # 1. 关键词检索
        keyword_results = self._keyword_search(query, top_k=top_k * 2)

        # 2. 向量检索
        vector_results = self._vector_search(query, top_k=top_k * 2)

        # 3. 合并去重
        combined = {}
        for hit in keyword_results + vector_results:
            key = f"{hit.source}_{hit.item_id}"
            if key not in combined or hit.score > combined[key].score:
                combined[key] = hit

        combined_results = list(combined.values())

        # 4. Reranker重排序
        if self.enable_rerank and self.reranker:
            # 转换为reranker格式
            rerank_input = [
                {
                    "source": hit.source,
                    "item_id": hit.item_id,
                    "score": float(hit.score),
                    "content": hit.content,
                }
                for hit in combined_results
            ]

            reranked = self.reranker.rerank(query, rerank_input, top_k=top_k)

            # 转换回MemoryHit格式
            results = [
                MemoryHit(
                    source=doc["source"],
                    item_id=doc["item_id"],
                    score=doc.get("rerank_score", doc["score"]),
                    content=doc["content"],
                )
                for doc in reranked
            ]
        else:
            # 不使用reranker，直接排序
            combined_results.sort(key=lambda x: x.score, reverse=True)
            results = combined_results[:top_k]

        return results

    def _tokenize(self, query: str) -> set[str]:
        """分词"""
        normalized = query.lower()
        for mark in ["、", "，", ",", "。", "：", ":", "；", ";"]:
            normalized = normalized.replace(mark, " ")

        tokens = {token for token in normalized.split() if token}
        compact = normalized.replace(" ", "")
        for size in (2, 3, 4):
            for index in range(0, max(0, len(compact) - size + 1)):
                tokens.add(compact[index : index + size])
        return tokens

    def _score(self, tokens: set[str], text: str) -> float:
        """计算关键词匹配分数"""
        return sum(1.0 for token in tokens if token and token in text)

    def add_session_note(self, note: str) -> None:
        """添加会话笔记"""
        import uuid

        self.session_notes.append(note)

        doc_id = f"session_{uuid.uuid4().hex}"
        self.documents[doc_id] = {
            "text": note,
            "source": "session_notes",
            "item_id": doc_id,
            "content": note,
        }
        self.embeddings[doc_id] = self.embedding_model.get_embedding(note)
