from __future__ import annotations

from travel_agent.memory.hybrid_rag import HybridRAGMemory
from travel_agent.tools.base import BaseTool
from travel_agent.tools.kb_tool import KnowledgeRetrievalTool
# 出行助手工具
from travel_agent.tools.destination_search_tool import DestinationSearchTool
from travel_agent.tools.weather_query_tool import WeatherQueryTool
from travel_agent.tools.budget_calculator_tool import BudgetCalculatorTool
from travel_agent.tools.visa_query_tool import VisaQueryTool
# 原有工具（出行场景不需要）
# from travel_agent.tools.sql_tool import SQLTool
# from travel_agent.tools.strategy_tool import StrategySimulatorTool
# from travel_agent.tools.weather_tool import WeatherTool


class ToolRegistry:
    def __init__(self, memory: HybridRAGMemory) -> None:
        tools: list[BaseTool] = [
            KnowledgeRetrievalTool(memory=memory),
            DestinationSearchTool(),
            WeatherQueryTool(),
            BudgetCalculatorTool(),
            VisaQueryTool(),
        ]
        self.tools = {tool.name: tool for tool in tools}

    def invoke(self, tool_name: str, args: dict) -> dict:
        if tool_name not in self.tools:
            raise KeyError(f"Unknown tool: {tool_name}")
        return self.tools[tool_name].invoke(args)
