from __future__ import annotations

from travel_agent.memory.hybrid_rag import HybridRAGMemory
from travel_agent.tools.base import BaseTool


class KnowledgeRetrievalTool(BaseTool):
    name = "knowledge_retrieval"
    description = "Retrieve business rules, metrics, and historical cases from hybrid memory."

    def __init__(self, memory: HybridRAGMemory) -> None:
        self.memory = memory

    def invoke(self, args: dict) -> dict:
        hits = self.memory.retrieve(args["query"], top_k=args.get("top_k", 5))
        return {"hits": [hit.model_dump() for hit in hits], "count": len(hits)}
