"""
LangGraph 迁移测试

验证 LangGraphReActAgent 与 CustomReActAgent 的功能一致性
"""
import pytest
from travel_agent.agent.react import CustomReActAgent, LangGraphReActAgent
from travel_agent.memory.hybrid_rag import HybridRAGMemory
from travel_agent.schemas import TaskContext
from travel_agent.tools.registry import ToolRegistry


class TestLangGraphMigration:
    """LangGraph 迁移测试套件"""

    @pytest.fixture
    def sample_task(self):
        """示例任务"""
        return TaskContext(
            instruction="分析虹桥机场18点的供需情况",
            city="Shanghai",
            region="Hongqiao Airport",
            date="2024-03-15",
            hour=18
        )

    @pytest.fixture
    def custom_agent(self):
        """CustomReActAgent 实例"""
        memory = HybridRAGMemory()
        tools = ToolRegistry(memory=memory)
        return CustomReActAgent(tools=tools, memory=memory)

    @pytest.fixture
    def langgraph_agent(self):
        """LangGraphReActAgent 实例"""
        memory = HybridRAGMemory()
        tools = ToolRegistry(memory=memory)
        return LangGraphReActAgent(tools=tools, memory=memory)

    def test_langgraph_agent_initialization(self, langgraph_agent):
        """测试 LangGraph Agent 初始化"""
        assert langgraph_agent is not None
        assert langgraph_agent.graph is not None
        assert langgraph_agent.max_steps == 6

    def test_langgraph_graph_structure(self, langgraph_agent):
        """测试图结构"""
        stats = langgraph_agent.get_graph_stats()

        # 检查节点数量
        assert stats["node_count"] == 6  # intent, memory, plan, tool, reflect, answer

        # 检查节点名称
        expected_nodes = ["intent", "memory", "plan", "tool", "reflect", "answer"]
        assert set(stats["nodes"]) == set(expected_nodes)

    def test_custom_agent_run(self, custom_agent, sample_task):
        """测试 CustomReActAgent 运行"""
        result = custom_agent.run(sample_task)

        # 验证基本输出
        assert result.intent != ""
        assert isinstance(result.plan, list)
        assert isinstance(result.steps, list)
        assert result.final_answer != ""
        assert result.status in ["success", "failed"]

    def test_langgraph_agent_run(self, langgraph_agent, sample_task):
        """测试 LangGraphReActAgent 运行"""
        result = langgraph_agent.run(sample_task)

        # 验证基本输出
        assert result.intent != ""
        assert isinstance(result.plan, list)
        assert isinstance(result.steps, list)
        assert result.final_answer != ""
        assert result.status in ["success", "failed"]

    def test_agents_output_structure(self, custom_agent, langgraph_agent, sample_task):
        """测试两个 Agent 的输出结构一致"""
        custom_result = custom_agent.run(sample_task)
        langgraph_result = langgraph_agent.run(sample_task)

        # 检查字段存在性
        assert hasattr(custom_result, 'intent')
        assert hasattr(custom_result, 'plan')
        assert hasattr(custom_result, 'steps')
        assert hasattr(custom_result, 'memory_hits')
        assert hasattr(custom_result, 'final_answer')
        assert hasattr(custom_result, 'status')

        assert hasattr(langgraph_result, 'intent')
        assert hasattr(langgraph_result, 'plan')
        assert hasattr(langgraph_result, 'steps')
        assert hasattr(langgraph_result, 'memory_hits')
        assert hasattr(langgraph_result, 'final_answer')
        assert hasattr(langgraph_result, 'status')

    def test_agents_step_count(self, custom_agent, langgraph_agent, sample_task):
        """测试两个 Agent 的步数在合理范围内"""
        custom_result = custom_agent.run(sample_task)
        langgraph_result = langgraph_agent.run(sample_task)

        # 步数应该在合理范围内
        assert 0 <= len(custom_result.steps) <= 6
        assert 0 <= len(langgraph_result.steps) <= 6

        # 两个 Agent 的步数应该接近（允许一定差异）
        step_diff = abs(len(custom_result.steps) - len(langgraph_result.steps))
        assert step_diff <= 2  # 允许最多2步的差异

    def test_langgraph_stream(self, langgraph_agent, sample_task):
        """测试 LangGraph 流式输出"""
        event_count = 0
        node_names = set()

        for event in langgraph_agent.stream(sample_task):
            event_count += 1
            for node_name, node_output in event.items():
                node_names.add(node_name)
                assert isinstance(node_output, dict)

        # 应该有多个事件
        assert event_count > 0

        # 应该经过主要节点
        expected_nodes = {"intent", "memory", "plan", "answer"}
        assert expected_nodes.issubset(node_names)

    def test_langgraph_debug_mode(self, sample_task):
        """测试 LangGraph 调试模式"""
        debug_agent = LangGraphReActAgent(
            memory=HybridRAGMemory(),
            tools=ToolRegistry(memory=HybridRAGMemory()),
            debug=True
        )

        result = debug_agent.run(sample_task)

        # 调试模式应该仍然正常工作
        assert result.status in ["success", "failed"]
        assert result.final_answer != ""

    def test_langgraph_different_max_steps(self, sample_task):
        """测试不同的最大步数设置"""
        for max_steps in [3, 6, 10]:
            agent = LangGraphReActAgent(
                memory=HybridRAGMemory(),
                tools=ToolRegistry(memory=HybridRAGMemory()),
                max_steps=max_steps
            )

            result = agent.run(sample_task)

            # 步数不应超过最大步数
            assert len(result.steps) <= max_steps

    def test_agents_memory_retrieval(self, custom_agent, langgraph_agent, sample_task):
        """测试记忆检索功能"""
        custom_result = custom_agent.run(sample_task)
        langgraph_result = langgraph_agent.run(sample_task)

        # 两个 Agent 都应该检索到记忆
        assert isinstance(custom_result.memory_hits, list)
        assert isinstance(langgraph_result.memory_hits, list)

    def test_agents_intent_classification(self, custom_agent, langgraph_agent, sample_task):
        """测试意图分类"""
        custom_result = custom_agent.run(sample_task)
        langgraph_result = langgraph_agent.run(sample_task)

        # 两个 Agent 应该识别出相同的意图（使用相同的 Planner）
        assert custom_result.intent == langgraph_result.intent

    def test_langgraph_multiple_tasks(self, langgraph_agent):
        """测试 LangGraph 处理多个任务"""
        tasks = [
            TaskContext(
                instruction="分析供需情况",
                city="Shanghai",
                region="Hongqiao Airport",
                date="2024-03-15",
                hour=18
            ),
            TaskContext(
                instruction="诊断取消率异常",
                city="Beijing",
                region="Railway Station",
                date="2024-03-16",
                hour=20
            ),
        ]

        for task in tasks:
            result = langgraph_agent.run(task)
            assert result.status in ["success", "failed"]
            assert result.final_answer != ""


class TestLangGraphNodes:
    """LangGraph 节点单元测试"""

    def test_intent_node(self):
        """测试意图识别节点"""
        from travel_agent.agent.langgraph_nodes import intent_node

        state = {
            "task": {
                "instruction": "分析供需",
                "city": "Shanghai",
                "region": "Hongqiao Airport",
                "date": "2024-03-15",
                "hour": 18
            }
        }

        result = intent_node(state, {})

        assert "intent" in result
        assert result["intent"] != ""
        assert result["step_count"] == 0

    def test_memory_node(self):
        """测试记忆检索节点"""
        from travel_agent.agent.langgraph_nodes import memory_node

        state = {
            "task": {
                "instruction": "分析虹桥机场供需",
                "city": "Shanghai",
                "region": "Hongqiao Airport",
                "date": "2024-03-15",
                "hour": 18
            }
        }

        result = memory_node(state, {})

        assert "memory_hits" in result
        assert isinstance(result["memory_hits"], list)

    def test_should_continue(self):
        """测试条件路由函数"""
        from travel_agent.agent.langgraph_nodes import should_continue

        # 测试 finish 动作
        state = {"next_action": "finish"}
        assert should_continue(state) == "answer"

        # 测试超过最大步数
        state = {
            "next_action": "tool",
            "step_count": 6,
            "max_steps": 6
        }
        assert should_continue(state) == "answer"

        # 测试继续执行
        state = {
            "next_action": "tool",
            "step_count": 2,
            "max_steps": 6
        }
        assert should_continue(state) == "continue"


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"])
