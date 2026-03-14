# LangGraph 迁移快速参考

## 🎯 一分钟迁移指南

### 安装
```bash
pip install -e .[agent]
```

### 基本使用

**旧方式 (CustomReActAgent)**:
```python
from travel_agent.agent.react import CustomReActAgent

agent = CustomReActAgent(tools=tools, memory=memory)
result = agent.run(task)
```

**新方式 (LangGraphReActAgent)**:
```python
from travel_agent.agent.react import LangGraphReActAgent

agent = LangGraphReActAgent(tools=tools, memory=memory)
result = agent.run(task)  # 接口完全相同！
```

---

## 📊 架构对比

### CustomReActAgent 流程
```
Task → Planner → [For Loop] → Tools → Result
              ↓
         每次循环:
         1. next_action()
         2. tools.invoke()
         3. _reflect()
```

### LangGraphReActAgent 流程
```
Task → intent → memory → plan → tool → reflect → (循环回 plan) → answer
       ↓         ↓        ↓      ↓        ↓
    识别意图  检索记忆  规划   执行工具  反思
```

---

## 🔧 关键文件

| 文件 | 说明 |
|------|------|
| `agent/react.py` | 两种 Agent 实现（可切换） |
| `agent/langgraph_state.py` | LangGraph 状态定义 |
| `agent/langgraph_nodes.py` | LangGraph 节点函数 |
| `agent/langgraph_agent.py` | LangGraph Agent 实现 |
| `examples/langgraph_demo.py` | 使用示例 |
| `tests/test_langgraph_migration.py` | 迁移测试 |

---

## 🚀 运行示例

```bash
# 基础示例
python examples/langgraph_demo.py --mode langgraph

# 流式输出
python examples/langgraph_demo.py --mode stream

# 图可视化
python examples/langgraph_demo.py --mode visualize

# 对比两个 Agent
python examples/langgraph_demo.py --mode compare

# 全部示例
python examples/langgraph_demo.py --mode all
```

---

## 💡 核心优势

### 1. **状态管理**
- ❌ 旧: 手动管理多个变量
- ✅ 新: State 对象自动管理

### 2. **可视化**
- ❌ 旧: 无
- ✅ 新: 自动生成流程图

### 3. **调试**
- ❌ 旧: print 调试
- ✅ 新: 内置断点 + LangSmith

### 4. **流式输出**
- ❌ 旧: 等待完整结果
- ✅ 新: 实时查看每个节点

---

## 🔄 迁移检查清单

- [ ] 安装 LangGraph 依赖
- [ ] 运行示例验证功能
- [ ] 运行测试确保一致性
- [ ] 尝试流式输出
- [ ] 生成图可视化
- [ ] 对比性能差异
- [ ] 更新文档和注释

---

## 📈 性能影响

| 指标 | CustomReActAgent | LangGraphReActAgent |
|------|-----------------|-------------------|
| 执行时间 | 基准 | +5-10% |
| 内存占用 | 基准 | 相近 |
| 可维护性 | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 可扩展性 | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| 调试友好度 | ⭐⭐ | ⭐⭐⭐⭐⭐ |

---

## 🎓 何时使用 LangGraph？

### ✅ 推荐使用
- 需要复杂的条件路由
- 多个 Agent 协作
- 需要可视化调试
- 需要流式输出
- 需要接入 LangSmith

### ❌ 暂不推荐
- 简单的线性流程
- 极致性能要求
- 快速原型验证

---

## 🔗 相关链接

- [完整迁移指南](./LANGGRAPH_MIGRATION.md)
- [LangGraph 官方文档](https://langchain-ai.github.io/langgraph/)
- [项目 README](../README.md)

---

## 💬 常见问题

**Q: 迁移会破坏现有代码吗？**
A: 不会，两种 Agent 可以共存，接口保持一致。

**Q: 性能会下降多少？**
A: 约 5-10% 的框架开销，但可维护性大幅提升。

**Q: 如何选择？**
A: 新项目建议直接用 LangGraph，旧项目可以逐步迁移。

---

**最后更新**: 2024-03-10
