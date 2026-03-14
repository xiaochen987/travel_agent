from __future__ import annotations

from travel_agent.agent.travel_planner import TravelRuleBasedPlanner
from travel_agent.memory.hybrid_rag import HybridRAGMemory
from travel_agent.schemas import AgentResult, AgentStep, TaskContext
from travel_agent.tools.registry import ToolRegistry


class CustomReActAgent:
    def __init__(
        self,
        tools: ToolRegistry,
        memory: HybridRAGMemory,
        planner: TravelRuleBasedPlanner | None = None,
        max_steps: int = 8,
    ) -> None:
        self.tools = tools
        self.memory = memory
        # 默认使用旅行规划器
        self.planner = planner or TravelRuleBasedPlanner()
        self.max_steps = max_steps

    def run(self, task: TaskContext) -> AgentResult:
        memory_hits = self.memory.retrieve(task.instruction, top_k=5)
        plan = self.planner.build_plan(task)
        steps: list[AgentStep] = []

        for step_index in range(self.max_steps):
            action, action_input, thought = self.planner.next_action(
                task=task,
                step_index=step_index,
                history=[step.model_dump() for step in steps],
            )
            if action == "finish":
                break

            observation = self.tools.invoke(action, action_input)
            reflection = self._reflect(action, observation)
            steps.append(
                AgentStep(
                    thought=thought,
                    action=action,
                    action_input=action_input,
                    observation=observation,
                    reflection=reflection,
                )
            )

        final_answer = self._compose_answer(task=task, memory_hits=memory_hits, steps=steps)
        return AgentResult(
            intent=self.planner.infer_intent(task),
            plan=plan,
            steps=steps,
            memory_hits=memory_hits,
            final_answer=final_answer,
        )

    def _reflect(self, action: str, observation: dict) -> str:
        """对观察结果进行反思"""
        if action == "destination_search":
            if "must_visit" in observation:
                return f"已找到{len(observation.get('must_visit', []))}个必游景点。"
            return "已获取目的地基本信息。"
        if action == "weather_query":
            if "forecast" in observation:
                return "已获取天气预报和穿衣建议。"
            return "已获取天气信息。"
        if action == "visa_query":
            if observation.get("visa_required") == "否":
                return "该目的地免签，出行便利。"
            return "已获取签证政策信息。"
        if action == "budget_calculator":
            total = observation.get("total_budget", 0)
            return f"已生成预算明细，总计{total}元。"
        if action == "knowledge_retrieval":
            hits = observation.get("hits", [])
            return f"已检索到{len(hits)}条相关知识。"
        return "已补充一轮信息。"

    def _compose_answer(self, task: TaskContext, memory_hits: list, steps: list[AgentStep]) -> str:
        """生成旅行建议回答"""
        parts = []

        # 标题
        if task.destination:
            parts.append(f"## {task.destination}旅行建议")

        # 1. 目的地概览
        for step in steps:
            if step.action == "destination_search":
                dest_info = step.observation
                if dest_info.get("best_season"):
                    parts.append(f"\n**最佳旅行时间**: {dest_info.get('best_season')}")
                if dest_info.get("must_visit"):
                    parts.append(f"\n**必游景点**:")
                    for spot in dest_info.get("must_visit", [])[:5]:
                        parts.append(f"- {spot.get('name')}: {spot.get('highlight', '')} ({spot.get('duration', '')})")
                if dest_info.get("food"):
                    parts.append(f"\n**美食推荐**:")
                    for food in dest_info.get("food", [])[:4]:
                        parts.append(f"- {food.get('name')}: {food.get('price', '')} {food.get('description', '')}")

        # 2. 天气信息
        for step in steps:
            if step.action == "weather_query":
                weather = step.observation
                if weather.get("overall_recommendation"):
                    parts.append(f"\n**天气建议**: {weather.get('overall_recommendation')}")
                if weather.get("packing_advice"):
                    parts.append(f"\n**打包建议**: {', '.join(weather.get('packing_advice', [])[:5])}")

        # 3. 签证信息
        for step in steps:
            if step.action == "visa_query":
                visa = step.observation
                if visa.get("visa_required") == "否":
                    parts.append(f"\n**签证**: 免签({visa.get('visa_free_policy', {}).get('stay_duration', '')})")
                elif visa.get("visa_required") == "是":
                    parts.append(f"\n**签证**: 需要办理签证")

        # 4. 预算信息
        for step in steps:
            if step.action == "budget_calculator":
                budget = step.observation
                parts.append(f"\n**费用预算** (人均{task.duration_days}天):")
                parts.append(f"- 总预算: {budget.get('total_budget', 0)}元")
                parts.append(f"- 住宿: {budget.get('breakdown', {}).get('accommodation', {}).get('total', 0)}元")
                parts.append(f"- 餐饮: {budget.get('breakdown', {}).get('food', {}).get('total', 0)}元")
                parts.append(f"- 交通: {budget.get('breakdown', {}).get('transport', {}).get('total', 0)}元")
                parts.append(f"- 景点: {budget.get('breakdown', {}).get('attraction', {}).get('total', 0)}元")
                if budget.get("emergency_fund"):
                    parts.append(f"- 应急资金: {budget.get('emergency_fund', 0)}元")

        # 5. 知识库信息
        if memory_hits:
            parts.append(f"\n**旅行贴士**:")
            for hit in memory_hits[:3]:
                parts.append(f"- {hit.content[:100]}...")

        # 6. 注意事项
        for step in steps:
            if step.action == "destination_search":
                tips = step.observation.get("tips", [])
                if tips:
                    parts.append(f"\n**注意事项**:")
                    for tip in tips[:3]:
                        parts.append(f"- {tip}")

        return "\n".join(parts) if parts else "抱歉，暂时无法生成完整的旅行建议，请提供更多具体信息。"


# 导入真实的 LangGraph 实现
# 可以通过选择使用哪个 Agent 实现
from travel_agent.agent.langgraph_agent import LangGraphReActAgent
