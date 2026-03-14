"""基于大模型的旅行规划器"""
from __future__ import annotations

import os
from typing import Any

from pydantic import BaseModel, Field


class IntentClassification(BaseModel):
    """意图分类结果"""
    intent: str = Field(
        description="意图类型",
        enum=[
            "itinerary_planning",
            "budget_estimation",
            "honeymoon_planning",
            "family_travel",
            "solo_travel",
            "general_travel_advice"
        ]
    )
    confidence: float = Field(
        description="置信度 (0-1)",
        ge=0.0,
        le=1.0
    )
    reasoning: str = Field(
        description="分类依据"
    )


class TravelLLMPlanner:
    """基于 LLM 的旅行规划器"""

    def __init__(
        self,
        provider: str | None = None,
        model: str | None = None,
        temperature: float = 0.0,
    ):
        """
        初始化 LLM 规划器

        Args:
            provider: LLM 提供商 (openai, anthropic, azure, local)
            model: 模型名称
            temperature: 温度参数
        """
        self.provider = provider or os.getenv("LLM_PROVIDER", "openai")
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.temperature = temperature
        self._llm = None
        self._init_llm()

    def _init_llm(self):
        """初始化 LLM 客户端"""
        if self.provider == "openai":
            self._init_openai()
        elif self.provider == "anthropic":
            self._init_anthropic()
        elif self.provider == "azure":
            self._init_azure()
        elif self.provider == "local":
            self._init_local()
        else:
            raise ValueError(f"不支持的 LLM 提供商: {self.provider}")

    def _init_openai(self):
        """初始化 OpenAI"""
        try:
            from langchain_openai import ChatOpenAI
            self._llm = ChatOpenAI(
                model=self.model,
                temperature=self.temperature,
                api_key=os.getenv("OPENAI_API_KEY"),
                base_url=os.getenv("OPENAI_API_BASE"),
            )
        except ImportError:
            raise ImportError(
                "请安装 langchain-openai: pip install langchain-openai"
            )

    def _init_anthropic(self):
        """初始化 Anthropic Claude"""
        try:
            from langchain_anthropic import ChatAnthropic
            self._llm = ChatAnthropic(
                model=os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-20241022"),
                temperature=self.temperature,
                api_key=os.getenv("ANTHROPIC_API_KEY"),
            )
        except ImportError:
            raise ImportError(
                "请安装 langchain-anthropic: pip install langchain-anthropic"
            )

    def _init_azure(self):
        """初始化 Azure OpenAI"""
        try:
            from langchain_openai import AzureChatOpenAI
            self._llm = AzureChatOpenAI(
                model=os.getenv("AZURE_OPENAI_MODEL"),
                temperature=self.temperature,
                api_key=os.getenv("AZURE_OPENAI_API_KEY"),
                azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
                api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
            )
        except ImportError:
            raise ImportError(
                "请安装 langchain-openai: pip install langchain-openai"
            )

    def _init_local(self):
        """初始化本地模型 (Ollama)"""
        try:
            from langchain_ollama import ChatOllama
            self._llm = ChatOllama(
                model=os.getenv("LOCAL_MODEL_NAME", "llama3.2"),
                temperature=self.temperature,
                base_url=os.getenv("LOCAL_MODEL_BASE_URL"),
            )
        except ImportError:
            raise ImportError(
                "请安装 langchain-ollama: pip install langchain-ollama"
            )

    def infer_intent(self, task: Any) -> str:
        """
        使用 LLM 推断任务意图

        Args:
            task: TaskContext 对象

        Returns:
            str: 意图类型
        """
        from travel_agent.schemas import TaskContext

        if not isinstance(task, TaskContext):
            task = TaskContext(**task) if isinstance(task, dict) else task

        # 构建提示词
        prompt = self._build_intent_prompt(task)

        try:
            # 使用结构化输出
            from langchain_core.output_parsers.openai_tools import (
                PydanticToolsParser,
            )
            from langchain_core.utils.function_calling import convert_to_openai_tool

            # 转换为 OpenAI 函数调用格式
            intent_tool = convert_to_openai_tool(IntentClassification)

            # 调用 LLM
            response = self._llm.bind_tools(
                [intent_tool],
                tool_choice="any"
            ).invoke(prompt)

            # 解析结果
            parser = PydanticToolsParser(tools=[IntentClassification])
            result = list(parser.invoke([response]))[0]

            return result.intent

        except Exception as e:
            # 如果结构化输出失败，回退到文本解析
            print(f"结构化输出失败，使用文本解析: {e}")
            return self._infer_intent_text_fallback(task)

    def _build_intent_prompt(self, task: TaskContext) -> str:
        """构建意图识别提示词"""
        return f"""分析以下旅行请求的意图类型。

请求内容：{task.instruction}

目的地：{task.destination or '未指定'}
出行天数：{task.duration_days} 天
预算：{task.budget} 元
出行人数：{task.travelers} 人
出行日期：{task.travel_date or '未指定'}
偏好：{', '.join(task.preferences) if task.preferences else '无'}

意图类型说明：
- itinerary_planning: 需要完整的行程规划，包括景点、住宿、交通等
- budget_estimation: 主要关注费用计算和预算分配
- honeymoon_planning: 蜜月旅行，需要浪漫、私密性强的推荐
- family_travel: 亲子/家庭旅行，需要考虑儿童友好、便利性
- solo_travel: 独自旅行，需要安全建议、独自活动推荐
- general_travel_advice: 一般性旅行建议，没有特定场景

请分析用户的请求，确定最合适的意图类型。
"""

    def _infer_intent_text_fallback(self, task: TaskContext) -> str:
        """文本解析后备方案"""
        prompt = self._build_intent_prompt(task) + """

请只返回意图类型名称（如 itinerary_planning），不要其他内容。"""

        response = self._llm.invoke(prompt)
        intent = response.content.strip().lower()

        # 映射到有效的意图类型
        valid_intents = [
            "itinerary_planning",
            "budget_estimation",
            "honeymoon_planning",
            "family_travel",
            "solo_travel",
            "general_travel_advice"
        ]

        # 清理响应
        intent = intent.replace("-", "_").replace(" ", "_")

        if intent in valid_intents:
            return intent

        # 尝试模糊匹配
        for valid_intent in valid_intents:
            if valid_intent in intent or intent in valid_intent:
                return valid_intent

        # 默认返回一般建议
        return "general_travel_advice"

    def build_plan(self, task: Any) -> list[str]:
        """使用 LLM 构建执行计划"""
        from travel_agent.schemas import TaskContext

        if not isinstance(task, TaskContext):
            task = TaskContext(**task) if isinstance(task, dict) else task

        intent = self.infer_intent(task)

        prompt = f"""为以下旅行请求生成执行计划。

请求内容：{task.instruction}
目的地：{task.destination or '未指定'}
意图类型：{intent}

请生成一个合理的执行计划，包含 5-7 个步骤。
每个步骤应该是一个简洁的行动描述。

格式：
步骤1：描述
步骤2：描述
...
"""

        response = self._llm.invoke(prompt)

        # 解析计划
        plan_text = response.content.strip()
        plan = []

        for line in plan_text.split('\n'):
            line = line.strip()
            # 移除步骤编号
            if line.startswith(('步骤', 'Step', 'step', '•', '-')):
                line = line.split('：', 1)[-1].split(':', 1)[-1].strip()
                if line:
                    plan.append(line)

        # 确保至少有基本步骤
        if len(plan) < 3:
            plan = [
                f"检索{task.destination or '目的地'}的相关信息",
                "查询天气和最佳旅行时间",
                "搜索住宿和交通建议",
                "计算旅行费用预算",
                "生成最终旅行建议"
            ]

        return plan

    def next_action(
        self,
        task: Any,
        step_index: int,
        history: list[dict[str, Any]]
    ) -> tuple[str, dict[str, Any], str]:
        """使用 LLM 决定下一步行动"""
        from travel_agent.schemas import TaskContext

        if not isinstance(task, TaskContext):
            task = TaskContext(**task) if isinstance(task, dict) else task

        # 如果已经执行了足够多的步骤，完成
        if step_index >= 5:
            return ("finish", {}, "已收集足够信息，生成最终旅行建议。")

        # 构建提示词
        available_tools = [
            "knowledge_retrieval",
            "destination_search",
            "weather_query",
            "visa_query",
            "budget_calculator",
        ]

        history_summary = ""
        if history:
            history_summary = "\n".join([
                f"- {i+1}. {step.get('action', 'unknown')}: {step.get('thought', '')}"
                for i, step in enumerate(history[-3:])
            ])

        prompt = f"""你是一个旅行规划助手。根据当前状态决定下一步行动。

任务：{task.instruction}
目的地：{task.destination or '未指定'}
当前步骤：{step_index + 1}

已执行的步骤：
{history_summary if history_summary else '无'}

可用工具：
1. knowledge_retrieval - 检索旅行知识库
2. destination_search - 搜索目的地详细信息（景点、美食、住宿）
3. weather_query - 查询天气信息
4. visa_query - 查询签证政策
5. budget_calculator - 计算费用预算

请决定下一步应该执行哪个工具。

返回格式（JSON）：
{{
    "action": "工具名称",
    "thought": "为什么选择这个工具"
}}
"""

        response = self._llm.invoke(prompt)
        response_text = response.content.strip()

        # 解析 JSON 响应
        try:
            import json
            result = json.loads(response_text)
            action = result.get("action", "knowledge_retrieval")
            thought = result.get("thought", "继续收集信息")

            # 构建参数
            action_input = self._build_action_input(action, task)
        except (json.JSONDecodeError, KeyError):
            # 解析失败，使用默认规则
            action, action_input, thought = self._fallback_next_action(task, step_index)

        return action, action_input, thought

    def _build_action_input(self, action: str, task: TaskContext) -> dict[str, Any]:
        """根据动作构建输入参数"""
        if action == "knowledge_retrieval":
            return {"query": task.instruction, "top_k": 5}
        elif action == "destination_search":
            return {"destination": task.destination, "preferences": task.preferences}
        elif action == "weather_query":
            return {
                "destination": task.destination,
                "date": task.travel_date,
                "days": min(task.duration_days, 7)
            }
        elif action == "visa_query":
            return {"destination": task.destination, "citizenship": "中国"}
        elif action == "budget_calculator":
            return {
                "destination": task.destination,
                "duration_days": task.duration_days,
                "travelers": task.travelers,
                "budget_level": self._infer_budget_level(
                    task.budget,
                    task.duration_days,
                    task.travelers
                )
            }
        return {}

    def _fallback_next_action(
        self,
        task: TaskContext,
        step_index: int
    ) -> tuple[str, dict[str, Any], str]:
        """后备的规则基下一步决策"""
        actions = [
            ("knowledge_retrieval", {"query": task.instruction, "top_k": 5},
             "先检索目的地相关的旅行知识、案例和贴士。"),
            ("destination_search",
             {"destination": task.destination, "preferences": task.preferences},
             "搜索目的地详细信息，包括景点、美食、住宿等。"),
            ("weather_query",
             {"destination": task.destination, "date": task.travel_date,
              "days": min(task.duration_days, 7)},
             "查询目的地天气，了解最佳旅行时间和穿衣建议。"),
            ("visa_query",
             {"destination": task.destination, "citizenship": "中国"},
             "查询目的地签证政策和入境要求。"),
            ("budget_calculator",
             {"destination": task.destination, "duration_days": task.duration_days,
              "travelers": task.travelers},
             "根据行程天数和人数计算详细费用预算。"),
        ]

        if step_index < len(actions):
            return actions[step_index]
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


class HybridTravelPlanner:
    """混合规划器：规则 + LLM"""

    def __init__(self, llm_planner: TravelLLMPlanner | None = None):
        """
        初始化混合规划器

        Args:
            llm_planner: LLM 规划器实例
        """
        from travel_agent.agent.travel_planner import TravelRuleBasedPlanner

        self.rule_planner = TravelRuleBasedPlanner()
        self.llm_planner = llm_planner or TravelLLMPlanner()
        self.confidence_threshold = 0.7

    def infer_intent(self, task: Any) -> str:
        """
        混合意图识别：先规则，置信度低时用 LLM

        Args:
            task: TaskContext 对象

        Returns:
            str: 意图类型
        """
        # 先尝试规则匹配
        rule_intent = self.rule_planner.infer_intent(task)

        # 如果规则匹配到明确的意图（不是默认的 general），直接返回
        if rule_intent != "general_travel_advice":
            return rule_intent

        # 规则无法确定，使用 LLM
        return self.llm_planner.infer_intent(task)

    def build_plan(self, task: Any) -> list[str]:
        """构建执行计划（使用 LLM）"""
        return self.llm_planner.build_plan(task)

    def next_action(
        self,
        task: Any,
        step_index: int,
        history: list[dict[str, Any]]
    ) -> tuple[str, dict[str, Any], str]:
        """决定下一步行动（使用 LLM）"""
        return self.llm_planner.next_action(task, step_index, history)
