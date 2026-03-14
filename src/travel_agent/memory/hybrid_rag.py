from __future__ import annotations

import json
from pathlib import Path

from travel_agent.config import DATA_DIR
from travel_agent.schemas import MemoryHit


class HybridRAGMemory:
    def __init__(self, base_dir: Path | None = None) -> None:
        self.base_dir = base_dir or DATA_DIR / "knowledge"
        self.sources = {
            "destinations": self._load("destinations.json"),
            "visa_policies": self._load("visa_policies.json"),
            "travel_tips": self._load("travel_tips.json"),
            "travel_cases": self._load("travel_cases.json"),
        }
        self.session_notes: list[str] = []

    def _load(self, name: str) -> list[dict]:
        with (self.base_dir / name).open("r", encoding="utf-8") as handle:
            return json.load(handle)

    def add_session_note(self, note: str) -> None:
        self.session_notes.append(note)

    def retrieve(self, query: str, top_k: int = 5) -> list[MemoryHit]:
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

        for index, note in enumerate(self.session_notes):
            score = self._score(tokens, note.lower())
            if score > 0:
                hits.append(
                    MemoryHit(
                        source="session_notes",
                        item_id=f"session_{index}",
                        score=score,
                        content=note,
                    )
                )
        return sorted(hits, key=lambda item: item.score, reverse=True)[:top_k]

    def _score(self, tokens: set[str], text: str) -> float:
        return sum(1.0 for token in tokens if token and token in text)

    def _tokenize(self, query: str) -> set[str]:
        normalized = query.lower()
        for mark in ["、", "，", ",", "。", "：", ":", "；", ";"]:
            normalized = normalized.replace(mark, " ")

        tokens = {token for token in normalized.split() if token}
        compact = normalized.replace(" ", "")
        for size in (2, 3, 4):
            for index in range(0, max(0, len(compact) - size + 1)):
                tokens.add(compact[index : index + size])
        return tokens
