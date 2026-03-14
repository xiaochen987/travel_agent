"""LangGraph Agent State 定义"""
from __future__ import annotations

from typing import Annotated, Any, Literal

from langchain_core.messages import BaseMessage
from pydantic import BaseModel, Field
from typing_extensions import TypedDict


class AgentState(TypedDict):
    """Agent 运行时状态"""

    # 输入
    task: dict[str, Any]  # TaskContext 序列化后的字典

    # 中间状态
    messages: Annotated[list[BaseMessage], "消息历史"]
    memory_hits: list[dict[str, Any]]  # MemoryHit 序列化后的列表
    steps: list[dict[str, Any]]  # AgentStep 序列化后的列表

    # 控制流
    next_action: str  # 下一步要执行的动作
    thought: str  # 当前思考
    action_input: dict[str, Any]  # 动作参数
    observation: dict[str, Any]  # 观察结果
    reflection: str  # 反思

    # 元数据
    intent: str  # 任务意图
    plan: list[str]  # 执行计划
    step_count: int  # 已执行步数
    max_steps: int  # 最大步数

    # 输出
    final_answer: str  # 最终答案
    status: Literal["success", "failed", "running"]  # 状态


class GraphConfig(BaseModel):
    """图配置"""
    max_steps: int = Field(default=6, description="最大执行步数")
    debug: bool = Field(default=False, description="调试模式")
