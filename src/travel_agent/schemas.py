from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class TaskContext(BaseModel):
    instruction: str
    destination: str = ""
    duration_days: int = 5
    budget: int = 5000
    travelers: int = 1
    travel_date: str = ""
    preferences: list[str] = Field(default_factory=list)
    # 兼容旧字段
    city: str = "Shanghai"
    region: str = ""
    date: str = ""
    hour: int = 0


class MemoryHit(BaseModel):
    source: str
    item_id: str
    score: float
    content: str


class AgentStep(BaseModel):
    thought: str
    action: str
    action_input: dict[str, Any] = Field(default_factory=dict)
    observation: dict[str, Any] = Field(default_factory=dict)
    reflection: str = ""


class AgentResult(BaseModel):
    intent: str
    plan: list[str]
    steps: list[AgentStep]
    memory_hits: list[MemoryHit]
    final_answer: str
    status: Literal["success", "failed"] = "success"
