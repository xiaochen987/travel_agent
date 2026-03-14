from __future__ import annotations

from typing import Any

from travel_agent.schemas import TaskContext


class TravelRuleBasedPlanner:
    """出行助手规则规划器"""

    def infer_intent(self, task: TaskContext) -> str:
        """推断任务意图"""
        text = task.instruction
        if "行程" in text or "规划" in text:
            return "itinerary_planning"
        if "预算" in text or "费用" in text:
            return "budget_estimation"
        if "蜜月" in text:
            return "honeymoon_planning"
        if "亲子" in text or "孩子" in text or "儿童" in text:
            return "family_travel"
        if "独自" in text or "一个人" in text or "solo" in text.lower():
            return "solo_travel"
        return "general_travel_advice"

    def build_plan(self, task: TaskContext) -> list[str]:
        """构建执行计划"""
        intent = self.infer_intent(task)
        destination = task.destination

        plan = [
            f"检索{destination}的目的地信息（景点、美食、文化）",
            "查询目的地天气和最佳旅行时间",
            "搜索住宿和交通建议",
            "计算旅行费用预算",
        ]

        if intent == "honeymoon_planning":
            plan.append("推荐浪漫活动和蜜月特色体验")
        elif intent == "family_travel":
            plan.append("推荐亲子友好景点和活动")
        elif intent == "solo_travel":
            plan.append("提供安全建议和独自旅行贴士")

        plan.append("综合信息并生成最终旅行建议")
        return plan

    def next_action(self, task: TaskContext, step_index: int, history: list[dict[str, Any]]) -> tuple[str, dict[str, Any], str]:
        """决定下一步行动"""
        if step_index == 0:
            return (
                "knowledge_retrieval",
                {"query": task.instruction, "top_k": 5},
                "先检索目的地相关的旅行知识、案例和贴士。",
            )

        if step_index == 1:
            return (
                "destination_search",
                {
                    "destination": task.destination,
                    "preferences": task.preferences
                },
                "搜索目的地详细信息，包括景点、美食、住宿等。",
            )

        if step_index == 2:
            return (
                "weather_query",
                {
                    "destination": task.destination,
                    "date": task.travel_date,
                    "days": min(task.duration_days, 7)
                },
                "查询目的地天气，了解最佳旅行时间和穿衣建议。",
            )

        if step_index == 3:
            return (
                "visa_query",
                {"destination": task.destination, "citizenship": "中国"},
                "查询目的地签证政策和入境要求。",
            )

        if step_index == 4:
            return (
                "budget_calculator",
                {
                    "destination": task.destination,
                    "duration_days": task.duration_days,
                    "travelers": task.travelers,
                    "budget_level": self._infer_budget_level(task.budget, task.duration_days, task.travelers)
                },
                "根据行程天数和人数计算详细费用预算。",
            )

        return ("finish", {}, "已收集足够信息，生成最终旅行建议。")

    def _infer_budget_level(self, budget: int, days: int, travelers: int) -> str:
        """推断预算水平"""
        daily_per_person = budget / (days * travelers)

        if daily_per_person < 500:
            return "budget"
        elif daily_per_person < 1000:
            return "mid"
        else:
            return "comfort"
