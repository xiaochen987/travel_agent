"""LangGraph 节点函数"""
from __future__ import annotations

from travel_agent.agent.travel_planner import TravelRuleBasedPlanner
from travel_agent.memory.hybrid_rag import HybridRAGMemory
from travel_agent.schemas import AgentStep, MemoryHit
from travel_agent.tools.registry import ToolRegistry


def intent_node(state: dict, config: dict) -> dict:
    """意图识别节点"""
    from travel_agent.schemas import TaskContext

    task_dict = state["task"]
    task = TaskContext(**task_dict)

    # 这里可以接入 LLM 进行意图识别
    # 当前使用规则 Planner
    planner = TravelRuleBasedPlanner()
    intent = planner.infer_intent(task)

    return {
        "intent": intent,
        "step_count": 0,
        "status": "running"
    }


def memory_node(state: dict, config: dict) -> dict:
    """记忆检索节点"""
    from travel_agent.memory.hybrid_rag import HybridRAGMemory

    task_dict = state["task"]
    instruction = task_dict.get("instruction", "")

    memory = HybridRAGMemory()
    memory_hits = memory.retrieve(instruction, top_k=5)

    # 序列化为字典
    memory_hits_dict = [
        {
            "source": hit.source,
            "item_id": hit.item_id,
            "score": hit.score,
            "content": hit.content
        }
        for hit in memory_hits
    ]

    return {"memory_hits": memory_hits_dict}


def plan_node(state: dict, config: dict) -> dict:
    """规划节点 - 决定下一步动作"""
    from travel_agent.schemas import TaskContext

    task_dict = state["task"]
    task = TaskContext(**task_dict)

    step_index = state.get("step_count", 0)
    steps = state.get("steps", [])

    # 使用 Planner 决定下一步
    planner = TravelRuleBasedPlanner()
    action, action_input, thought = planner.next_action(
        task=task,
        step_index=step_index,
        history=steps
    )

    # 生成执行计划（首次）
    plan = state.get("plan")
    if plan is None:
        plan = planner.build_plan(task)

    return {
        "next_action": action,
        "action_input": action_input,
        "thought": thought,
        "plan": plan or []
    }


def tool_node(state: dict, config: dict) -> dict:
    """工具执行节点"""
    from travel_agent.tools.registry import ToolRegistry

    # 从 config 或 state 获取 tools
    # 这里简化处理，实际应该从 config 传入
    from travel_agent.memory.hybrid_rag import HybridRAGMemory
    memory = HybridRAGMemory()
    tools = ToolRegistry(memory=memory)

    action = state["next_action"]
    action_input = state["action_input"]

    # 调用工具
    observation = tools.invoke(action, action_input)

    return {
        "observation": observation,
        "step_count": state.get("step_count", 0) + 1
    }


def reflect_node(state: dict, config: dict) -> dict:
    """反思节点 - 分析观察结果"""
    action = state["next_action"]
    observation = state["observation"]

    reflection = _generate_reflection(action, observation)

    # 创建步骤记录
    step = {
        "thought": state.get("thought", ""),
        "action": action,
        "action_input": state.get("action_input", {}),
        "observation": observation,
        "reflection": reflection
    }

    # 添加到步骤历史
    steps = state.get("steps", [])
    steps.append(step)

    return {
        "reflection": reflection,
        "steps": steps
    }


def answer_node(state: dict, config: dict) -> dict:
    """生成最终答案节点"""
    from travel_agent.schemas import TaskContext

    task_dict = state["task"]
    task = TaskContext(**task_dict)

    memory_hits_dicts = state.get("memory_hits", [])
    steps_dicts = state.get("steps", [])

    # 反序列化
    memory_hits = [MemoryHit(**hit) for hit in memory_hits_dicts]
    steps = [AgentStep(**step) for step in steps_dicts]

    final_answer = _compose_answer(task, memory_hits, steps)

    return {
        "final_answer": final_answer,
        "status": "success"
    }


# 辅助函数
def _generate_reflection(action: str, observation: dict) -> str:
    """生成反思内容"""
    if action == "sql_query":
        if observation.get("supply_demand_gap", 1.0) > 1.15 or observation.get("cancel_rate", 0.0) > 0.12:
            return "核心指标确认存在供给紧张或履约异常。"
        return "指标未显示显著异常，建议细化到更小时间窗。"
    if action == "weather":
        if observation.get("condition") in {"light_rain", "moderate_rain", "heavy_rain"}:
            return "天气属于核心扰动变量。"
        return "天气影响较小。"
    if action == "strategy_simulator":
        return "策略模拟结果可用于形成最终建议。"
    return "已补充一轮证据。"


def _compose_answer(task, memory_hits: list, steps: list) -> str:
    """组合最终答案"""
    facts: list[str] = []
    recommendation = ""

    for step in steps:
        if step.action == "weather":
            facts.append(
                f"天气为{step.observation.get('condition')}，影响因子 {step.observation.get('impact_factor')}。"
            )
        if step.action == "sql_query":
            facts.append(
                "供需缺口 {gap}，取消率 {cancel}，应答率 {resp}。".format(
                    gap=step.observation.get("supply_demand_gap"),
                    cancel=step.observation.get("cancel_rate"),
                    resp=step.observation.get("response_rate"),
                )
            )
        if step.action == "strategy_simulator":
            recommendation = (
                "建议采用 {name}，预算 {budget} 元，预估 ROI {roi}，预估应答率提升 {lift}。".format(
                    name=step.observation.get("strategy_name"),
                    budget=step.observation.get("budget"),
                    roi=step.observation.get("estimated_roi"),
                    lift=step.observation.get("response_rate_lift"),
                )
            )

    memory_summary = "；".join(hit.content for hit in memory_hits[:2])
    prefix = f"针对{task.region}{task.hour}点场景，综合判断存在供需与履约压力。"
    detail = " ".join(facts)
    memory_text = f"参考规则与案例：{memory_summary}" if memory_summary else ""
    return f"{prefix} {detail} {memory_text} {recommendation}".strip()


# 条件边函数
def should_continue(state: dict) -> str:
    """决定是否继续执行或结束"""
    action = state.get("next_action", "")

    # 如果是 finish 动作，直接生成答案
    if action == "finish":
        return "answer"

    # 检查是否超过最大步数
    step_count = state.get("step_count", 0)
    max_steps = state.get("max_steps", 6)

    if step_count >= max_steps:
        return "answer"

    # 继续循环
    return "continue"
