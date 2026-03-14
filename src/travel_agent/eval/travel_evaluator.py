"""
出行助手评估框架

评估维度：
1. 任务完成率：是否能完整解决用户问题
2. 信息准确性：检索的知识是否准确
3. 响应质量：回答是否结构化、易读
4. 工具使用准确性：是否正确调用相关工具
5. 推理能力：是否能合理推理和综合信息
6. 实用性：给出的建议是否有实际价值
"""

from __future__ import annotations

import json
from pathlib import Path

from travel_agent.agent.react import CustomReActAgent
from travel_agent.config import DATA_DIR
from travel_agent.memory.hybrid_rag import HybridRAGMemory
from travel_agent.schemas import AgentResult, TaskContext
from travel_agent.tools.registry import ToolRegistry


class TravelAgentEvaluator:
    """出行助手能力评估器"""

    def __init__(self) -> None:
        self.memory = HybridRAGMemory()
        self.tools = ToolRegistry(memory=self.memory)
        self.agent = CustomReActAgent(tools=self.tools, memory=self.memory)

    def evaluate(self, tasks_file: Path) -> dict:
        """评估助手在任务集上的表现"""
        # 加载任务
        with tasks_file.open("r", encoding="utf-8") as f:
            tasks = [json.loads(line) for line in f]

        results = []
        for task in tasks:
            task_context = TaskContext(
                instruction=task["instruction"],
                destination=task.get("destination", ""),
                duration_days=task.get("duration_days", 5),
                budget=task.get("budget", 5000),
                travelers=task.get("travelers", 1),
                travel_date=task.get("travel_date", "2025-03-15"),
                preferences=task.get("preferences", []),
            )

            result = self.agent.run(task_context)
            evaluation = self._evaluate_single_task(task, result)
            results.append(evaluation)

        # 计算总体指标
        return self._calculate_overall_metrics(results)

    def _evaluate_single_task(self, task: dict, result: AgentResult) -> dict:
        """评估单个任务"""
        instruction = task["instruction"]
        expected_tools = task.get("expected_tools", [])

        # 提取关键字段
        steps = result.steps
        final_answer = result.final_answer
        memory_hits = result.memory_hits

        # 1. 任务完成率评估
        completion_score = self._evaluate_completion(instruction, final_answer)

        # 2. 工具使用准确性
        tool_score = self._evaluate_tool_usage(steps, expected_tools)

        # 3. 信息准确性
        accuracy_score = self._evaluate_accuracy(result)

        # 4. 响应质量
        quality_score = self._evaluate_quality(final_answer, steps)

        # 5. 推理能力
        reasoning_score = self._evaluate_reasoning(steps)

        # 6. 实用性
        usefulness_score = self._evaluate_usefulness(final_answer)

        # 综合得分
        total_score = (
            completion_score * 0.25 +
            tool_score * 0.15 +
            accuracy_score * 0.20 +
            quality_score * 0.15 +
            reasoning_score * 0.15 +
            usefulness_score * 0.10
        )

        return {
            "task": instruction[:50] + "...",
            "scores": {
                "completion": round(completion_score, 2),
                "tool_usage": round(tool_score, 2),
                "accuracy": round(accuracy_score, 2),
                "quality": round(quality_score, 2),
                "reasoning": round(reasoning_score, 2),
                "usefulness": round(usefulness_score, 2),
                "total": round(total_score, 2)
            },
            "details": {
                "expected_tools": expected_tools,
                "used_tools": [step.action for step in steps],
                "step_count": len(steps),
                "memory_hits": len(memory_hits)
            }
        }

    def _evaluate_completion(self, instruction: str, answer: str) -> float:
        """评估任务完成率"""
        # 检查是否回答了所有要求
        requirements = []
        if "行程" in instruction or "景点" in instruction:
            requirements.append("景点推荐")
        if "住宿" in instruction:
            requirements.append("住宿建议")
        if "美食" in instruction:
            requirements.append("美食推荐")
        if "费用" in instruction or "预算" in instruction:
            requirements.append("费用估算")
        if "交通" in instruction:
            requirements.append("交通方案")
        if "注意事项" in instruction:
            requirements.append("注意事项")

        completed = sum(1 for req in requirements if req in answer or any(keyword in answer for keyword in [req, req.replace("推荐", ""), req.replace("建议", "")]))
        return (completed / len(requirements) * 100) if requirements else 50.0

    def _evaluate_tool_usage(self, steps: list, expected_tools: list) -> float:
        """评估工具使用准确性"""
        used_tools = [step.action for step in steps]
        if not expected_tools:
            return 80.0  # 默认分数

        # 计算使用的工具中有多少是预期的
        relevant_tools = [tool for tool in used_tools if tool in expected_tools]
        precision = len(relevant_tools) / len(used_tools) if used_tools else 0

        # 计算预期工具有多少被使用
        recall = len(relevant_tools) / len(expected_tools) if expected_tools else 0

        # F1分数
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0
        return f1 * 100

    def _evaluate_accuracy(self, result: AgentResult) -> float:
        """评估信息准确性"""
        # 检查是否从知识库中检索到了相关信息
        memory_hits = result.memory_hits
        if len(memory_hits) >= 3:
            return 90.0
        elif len(memory_hits) >= 1:
            return 70.0
        else:
            return 50.0

    def _evaluate_quality(self, answer: str, steps: list) -> float:
        """评估响应质量"""
        score = 50.0

        # 检查是否有结构化输出
        if len(answer) > 100:
            score += 10
        if len(answer) > 300:
            score += 10

        # 检查是否有数字和具体信息
        import re
        if re.search(r'\d+', answer):
            score += 10

        # 检查是否有分类信息（如景点、美食等）
        categories = ["景点", "住宿", "美食", "交通", "费用", "预算", "注意"]
        if any(cat in answer for cat in categories):
            score += 10

        # 检查推理步骤
        if len(steps) >= 3:
            score += 10

        return min(score, 100.0)

    def _evaluate_reasoning(self, steps: list) -> float:
        """评估推理能力"""
        if not steps:
            return 30.0

        score = 50.0

        # 检查是否有思考过程
        for step in steps:
            if step.thought and len(step.thought) > 10:
                score += 10
            if step.reflection and len(step.reflection) > 5:
                score += 10
            if step.observation:
                score += 10

        # 检查推理步骤的逻辑性
        actions = [step.action for step in steps]
        # 合理的工具调用顺序
        if "destination_search" in actions and "budget_calculator" in actions:
            if actions.index("destination_search") < actions.index("budget_calculator"):
                score += 10

        return min(score, 100.0)

    def _evaluate_usefulness(self, answer: str) -> float:
        """评估实用性"""
        score = 50.0

        # 检查是否有具体数字（价格、时间等）
        import re
        numbers = re.findall(r'\d+', answer)
        if len(numbers) >= 3:
            score += 15
        elif len(numbers) >= 1:
            score += 10

        # 检查是否有具体建议
        suggestions = ["建议", "推荐", "适合", "最佳"]
        if any(sug in answer for sug in suggestions):
            score += 15

        # 检查是否有注意事项或提示
        tips = ["注意", "提示", "贴士", "小心", "重要"]
        if any(tip in answer for tip in tips):
            score += 10

        # 检查是否有多选项
        if "或" in answer or "可以选择" in answer:
            score += 10

        return min(score, 100.0)

    def _calculate_overall_metrics(self, results: list) -> dict:
        """计算总体指标"""
        if not results:
            return {"error": "No results to evaluate"}

        # 计算平均分
        avg_scores = {}
        for key in ["completion", "tool_usage", "accuracy", "quality", "reasoning", "usefulness", "total"]:
            scores = [r["scores"][key] for r in results]
            avg_scores[key] = round(sum(scores) / len(scores), 2)

        # 计算通过率（总分>60为通过）
        passed = sum(1 for r in results if r["scores"]["total"] >= 60)
        pass_rate = round(passed / len(results) * 100, 2)

        # 统计工具使用情况
        tool_usage = {}
        for result in results:
            for tool in result["details"]["used_tools"]:
                tool_usage[tool] = tool_usage.get(tool, 0) + 1

        return {
            "total_tasks": len(results),
            "pass_rate": pass_rate,
            "average_scores": avg_scores,
            "grade": self._get_grade(avg_scores["total"]),
            "tool_usage_stats": tool_usage,
            "individual_results": results
        }

    def _get_grade(self, score: float) -> str:
        """根据分数给出等级"""
        if score >= 90:
            return "优秀 (A)"
        elif score >= 80:
            return "良好 (B)"
        elif score >= 70:
            return "中等 (C)"
        elif score >= 60:
            return "及格 (D)"
        else:
            return "不及格 (F)"
