# LangGraph 迁移指南

本文档说明如何将当前的 CustomReActAgent 迁移到 LangGraphReActAgent。

## 📋 目录

1. [快速开始](#快速开始)
2. [迁移步骤](#迁移步骤)
3. [使用示例](#使用示例)
4. [对比分析](#对比分析)
5. [常见问题](#常见问题)

---

## 🚀 快速开始

### 1. 安装依赖

```bash
# 安装 LangGraph 相关依赖
pip install -e .[agent]

# 或手动安装
pip install langgraph>=0.2.0 langchain-core>=0.3.0
```

### 2. 运行示例

```bash
# 运行 LangGraph Agent 示例
python examples/langgraph_demo.py --mode langgraph

# 查看流式输出
python examples/langgraph_demo.py --mode stream

# 生成图可视化
python examples/langgraph_demo.py --mode visualize

# 对比两个 Agent
python examples/langgraph_demo.py --mode compare
```

---

## 🔄 迁移步骤

### 步骤 1: 理解架构变化

**原始架构 (CustomReActAgent)**:
```
Task → Planner → For Loop → Tools → Result
```

**LangGraph 架构**:
```
Task → intent → memory → plan → tool → reflect → (循环) → answer
```

### 步骤 2: 定义 State

创建 `AgentState` 来管理整个流程的状态：

```python
class AgentState(TypedDict):
    task: dict[str, Any]
    messages: list[BaseMessage]
    memory_hits: list[dict[str, Any]]
    steps: list[dict[str, Any]]
    next_action: str
    thought: str
    action_input: dict[str, Any]
    observation: dict[str, Any]
    reflection: str
    intent: str
    plan: list[str]
    step_count: int
    max_steps: int
    final_answer: str
    status: Literal["success", "failed", "running"]
```

### 步骤 3: 创建节点函数

将原来的单一 `run()` 方法拆分为多个节点：

| 节点 | 功能 | 原代码位置 |
|------|------|-----------|
| `intent_node` | 意图识别 | `planner.infer_intent()` |
| `memory_node` | 记忆检索 | `memory.retrieve()` |
| `plan_node` | 规划下一步 | `planner.next_action()` |
| `tool_node` | 执行工具 | `tools.invoke()` |
| `reflect_node` | 反思结果 | `_reflect()` |
| `answer_node` | 生成答案 | `_compose_answer()` |

### 步骤 4: 构建图结构

```python
workflow = StateGraph(AgentState)

# 添加节点
workflow.add_node("intent", intent_node)
workflow.add_node("memory", memory_node)
workflow.add_node("plan", plan_node)
workflow.add_node("tool", tool_node)
workflow.add_node("reflect", reflect_node)
workflow.add_node("answer", answer_node)

# 定义流转逻辑
workflow.set_entry_point("intent")
workflow.add_edge("intent", "memory")
workflow.add_edge("memory", "plan")
workflow.add_conditional_edges("plan", should_continue, {...})
workflow.add_edge("tool", "reflect")
workflow.add_edge("reflect", "plan")  # 循环
workflow.add_edge("answer", END)

# 编译
graph = workflow.compile(checkpointer=MemorySaver())
```

### 步骤 5: 迁移调用代码

**之前**:
```python
agent = CustomReActAgent(tools=tools, memory=memory)
result = agent.run(task)
```

**之后**:
```python
agent = LangGraphReActAgent(tools=tools, memory=memory)
result = agent.run(task)  # 接口保持一致
```

---

## 💡 使用示例

### 基础使用

```python
from travel_agent.agent.react import LangGraphReActAgent
from travel_agent.schemas import TaskContext
from travel_agent.memory.hybrid_rag import HybridRAGMemory
from travel_agent.tools.registry import ToolRegistry

# 创建 Agent
memory = HybridRAGMemory()
tools = ToolRegistry(memory=memory)
agent = LangGraphReActAgent(tools=tools, memory=memory)

# 创建任务
task = TaskContext(
    instruction="分析虹桥机场晚高峰供需情况",
    city="Shanghai",
    region="Hongqiao Airport",
    date="2024-03-15",
    hour=18
)

# 运行
result = agent.run(task)
print(result.final_answer)
```

### 流式输出

```python
# 实时查看执行过程
for event in agent.stream(task):
    for node_name, node_output in event.items():
        print(f"Node: {node_name}")
        print(f"Output: {node_output}")
```

### 图可视化

```python
# 生成流程图
agent.visualize("outputs/graph.png")

# 获取统计信息
stats = agent.get_graph_stats()
print(stats)
```

---

## 📊 对比分析

### 功能对比

| 特性 | CustomReActAgent | LangGraphReActAgent |
|------|-----------------|-------------------|
| 基本功能 | ✅ | ✅ |
| 状态管理 | 手动 | 自动 |
| 可视化 | ❌ | ✅ |
| 流式输出 | ❌ | ✅ |
| 调试模式 | ❌ | ✅ |
| 检查点 | ❌ | ✅ |
| 节点独立测试 | ❌ | ✅ |
| LangSmith 集成 | ❌ | ✅ |
| 代码复杂度 | 低 | 中 |
| 学习曲线 | 低 | 中 |

### 性能对比

- **执行速度**: CustomReActAgent 稍快（没有额外框架开销）
- **内存占用**: 两者相近
- **可扩展性**: LangGraphReActAgent 更优

---

## ❓ 常见问题

### Q1: 必须迁移到 LangGraph 吗？

**A**: 不是必须的。如果你的需求是：
- 简单的线性流程
- 不需要复杂的状态管理
- 不需要可视化和调试

那么 CustomReActAgent 已经足够。

### Q2: 迁移后性能会下降吗？

**A**: LangGraph 有一定的框架开销（约 5-10%），但带来的可维护性和可扩展性提升远大于性能损失。

### Q3: 可以逐步迁移吗？

**A**: 可以！两个 Agent 可以共存：
```python
# 使用传统 Agent
custom_agent = CustomReActAgent(tools=tools, memory=memory)

# 使用 LangGraph Agent
langgraph_agent = LangGraphReActAgent(tools=tools, memory=memory)

# 根据场景选择
```

### Q4: 如何调试 LangGraph？

**A**: 有多种方式：
```python
# 1. 启用调试模式
agent = LangGraphReActAgent(debug=True)

# 2. 使用断点
compiled_graph = workflow.compile(
    interrupt_before=["tool"]  # 在 tool 节点前暂停
)

# 3. 使用 LangSmith
export LANGCHAIN_TRACING_V2="true"
export LANGCHAIN_API_KEY="your-key"
```

### Q5: 能否接入真实 LLM？

**A**: 可以！修改 `plan_node` 使用 LLM：
```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="gpt-4")

def plan_node(state: dict, config: dict) -> dict:
    # 使用 LLM 决定下一步
    response = llm.invoke(state["messages"])
    # ...
```

---

## 🛠️ 高级用法

### 自定义节点

```python
def custom_node(state: dict, config: dict) -> dict:
    # 你的自定义逻辑
    return {"custom_field": "value"}

workflow.add_node("custom", custom_node)
```

### 子图嵌套

```python
# 创建子图
subgraph = StateGraph(SubState)
# ... 添加子图节点

# 嵌入主图
main_graph.add_node("subtask", subgraph.compile())
```

### 条件路由

```python
def complex_router(state: dict) -> str:
    if state.get("error_count", 0) > 3:
        return "error_handler"
    if state.get("confidence", 0) > 0.9:
        return "final_answer"
    return "continue_research"

workflow.add_conditional_edges(
    "evaluate",
    complex_router,
    {
        "error_handler": "error_handler",
        "final_answer": "final_answer",
        "continue_research": "research"
    }
)
```

---

## 📚 参考资源

- [LangGraph 官方文档](https://langchain-ai.github.io/langgraph/)
- [LangChain 文档](https://python.langchain.com/)
- [LangSmith 文档](https://docs.smith.langchain.com/)

---

## 🤝 贡献

如果你在迁移过程中遇到问题或有改进建议，欢迎：
1. 提交 Issue
2. 发起 Pull Request
3. 分享你的使用经验

---

## 📝 更新日志

- **2024-03-10**: 初始版本，支持基本迁移
- 后续持续更新...

---

**Happy Coding! 🚀**
