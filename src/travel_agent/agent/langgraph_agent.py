"""LangGraph Agent 实现"""
from __future__ import annotations

from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import END, StateGraph
from langgraph.checkpoint.memory import MemorySaver

from travel_agent.agent.langgraph_nodes import (
    answer_node,
    intent_node,
    memory_node,
    plan_node,
    reflect_node,
    should_continue,
    tool_node,
)
from travel_agent.agent.langgraph_state import AgentState, GraphConfig
from travel_agent.memory.hybrid_rag import HybridRAGMemory
from travel_agent.schemas import AgentResult, AgentStep, MemoryHit, TaskContext
from travel_agent.tools.registry import ToolRegistry


class LangGraphReActAgent:
    """基于 LangGraph 的 ReAct Agent"""

    def __init__(
        self,
        tools: ToolRegistry | None = None,
        memory: HybridRAGMemory | None = None,
        max_steps: int = 6,
        debug: bool = False,
    ):
        """
        初始化 LangGraph Agent

        Args:
            tools: 工具注册表
            memory: 记忆系统
            max_steps: 最大执行步数
            debug: 调试模式
        """
        self.tools = tools or ToolRegistry(memory=memory or HybridRAGMemory())
        self.memory = memory or HybridRAGMemory()
        self.max_steps = max_steps
        self.debug = debug

        # 构建图
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """构建 LangGraph 工作流"""
        # 创建状态图
        workflow = StateGraph(AgentState)

        # 添加节点
        workflow.add_node("intent", intent_node)
        workflow.add_node("memory", memory_node)
        workflow.add_node("plan", plan_node)
        workflow.add_node("tool", tool_node)
        workflow.add_node("reflect", reflect_node)
        workflow.add_node("answer", answer_node)

        # 设置入口点
        workflow.set_entry_point("intent")

        # 添加边（定义流转逻辑）
        # intent -> memory
        workflow.add_edge("intent", "memory")

        # memory -> plan
        workflow.add_edge("memory", "plan")

        # plan -> tool 或 plan -> answer（条件边）
        workflow.add_conditional_edges(
            "plan",
            should_continue,
            {
                "continue": "tool",
                "answer": "answer"
            }
        )

        # tool -> reflect
        workflow.add_edge("tool", "reflect")

        # reflect -> plan（循环回规划节点）
        workflow.add_edge("reflect", "plan")

        # answer -> END
        workflow.add_edge("answer", END)

        # 编译图（添加检查点支持，用于记忆和中断）
        memory_saver = MemorySaver()
        compiled_graph = workflow.compile(checkpointer=memory_saver)

        return compiled_graph

    def run(self, task: TaskContext) -> AgentResult:
        """
        运行 Agent

        Args:
            task: 任务上下文

        Returns:
            AgentResult: Agent 执行结果
        """
        # 初始化状态
        initial_state: AgentState = {
            "task": task.model_dump(),
            "messages": [
                SystemMessage(content="你是出行运营智能体，负责分析供需、诊断异常、推荐策略。"),
                HumanMessage(content=task.instruction)
            ],
            "memory_hits": [],
            "steps": [],
            "next_action": "",
            "thought": "",
            "action_input": {},
            "observation": {},
            "reflection": "",
            "intent": "",
            "plan": [],
            "step_count": 0,
            "max_steps": self.max_steps,
            "final_answer": "",
            "status": "running"
        }

        # 配置
        config = {
            "configurable": {
                "thread_id": f"task_{task.city}_{task.region}_{task.date}_{task.hour}",
                "max_steps": self.max_steps,
                "debug": self.debug
            }
        }

        # 执行图
        if self.debug:
            # 调试模式：打印每个节点的输出
            for event in self.graph.stream(initial_state, config):
                node_name = list(event.keys())[0]
                node_output = event[node_name]
                print(f"\n🔵 Node: {node_name}")
                print(f"Output: {node_output}")
        else:
            # 正常模式：只获取最终结果
            final_state = self.graph.invoke(initial_state, config)

        # 获取最终状态
        final_state = self.graph.get_state(config).values if self.debug else self.graph.invoke(initial_state, config)

        # 转换为 AgentResult
        return self._convert_to_result(final_state, task)

    def _convert_to_result(self, final_state: dict, task: TaskContext) -> AgentResult:
        """将图状态转换为 AgentResult"""
        # 反序列化
        memory_hits = [
            MemoryHit(**hit)
            for hit in final_state.get("memory_hits", [])
        ]
        steps = [
            AgentStep(**step)
            for step in final_state.get("steps", [])
        ]

        return AgentResult(
            intent=final_state.get("intent", ""),
            plan=final_state.get("plan", []),
            steps=steps,
            memory_hits=memory_hits,
            final_answer=final_state.get("final_answer", ""),
            status=final_state.get("status", "failed")
        )

    def stream(self, task: TaskContext):
        """
        流式执行 Agent，实时返回中间结果

        Args:
            task: 任务上下文

        Yields:
            dict: 每个节点的输出
        """
        # 初始化状态
        initial_state: AgentState = {
            "task": task.model_dump(),
            "messages": [
                SystemMessage(content="你是出行运营智能体，负责分析供需、诊断异常、推荐策略。"),
                HumanMessage(content=task.instruction)
            ],
            "memory_hits": [],
            "steps": [],
            "next_action": "",
            "thought": "",
            "action_input": {},
            "observation": {},
            "reflection": "",
            "intent": "",
            "plan": [],
            "step_count": 0,
            "max_steps": self.max_steps,
            "final_answer": "",
            "status": "running"
        }

        # 配置
        config = {
            "configurable": {
                "thread_id": f"task_{task.city}_{task.region}_{task.date}_{task.hour}",
                "max_steps": self.max_steps,
                "debug": self.debug
            }
        }

        # 流式执行
        for event in self.graph.stream(initial_state, config):
            yield event

    def visualize(self, output_path: str | None = None) -> str:
        """
        可视化图结构

        Args:
            output_path: 输出文件路径（可选）

        Returns:
            str: Mermaid 图表代码
        """
        try:
            from IPython.display import Image, display
            # 生成图片
            img_data = self.graph.get_graph().draw_mermaid_png()

            if output_path:
                with open(output_path, "wb") as f:
                    f.write(img_data)

            # 在 Jupyter 中显示
            display(Image(img_data))

            return "Graph visualization generated"
        except Exception as e:
            # 如果无法生成图片，返回 Mermaid 代码
            mermaid_code = self.graph.get_graph().draw_mermaid()
            print("Mermaid code:")
            print(mermaid_code)
            return mermaid_code

    def get_graph_stats(self) -> dict[str, Any]:
        """获取图统计信息"""
        return {
            "node_count": len(self.graph.nodes),
            "nodes": list(self.graph.nodes.keys()),
            "max_steps": self.max_steps,
            "debug_mode": self.debug
        }
