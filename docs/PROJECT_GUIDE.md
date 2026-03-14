# 🌏 出行建议助手项目

> 基于 **ReAct 框架 + 混合 RAG** 的垂域 AI 助手完整实现

---

## 📋 项目概述

### 核心功能
这是一个面向旅行规划的垂域 AI 助手，能够：
- 🗺️ **智能行程规划**：景点推荐、美食推荐、隐藏打卡地
- 🌤️ **天气查询**：多日天气预报、穿衣建议、最佳旅行时间
- 💰 **费用预算**：自动计算住宿、餐饮、交通、景点等费用明细
- 🛂 **签证查询**：各国签证政策、办理流程、注意事项
- 📚 **知识库检索**：目的地攻略、旅行贴士、真实案例

### 技术亮点
- ✅ **ReAct Agent**：推理-行动循环框架
- ✅ **混合 RAG**：知识库检索 + 工具调用
- ✅ **规则规划器**：基于意图的任务分解
- ✅ **多工具协同**：5个专用工具无缝协作
- ✅ **完整评估体系**：6维度能力评估框架

---

## 🏗️ 技术架构

### 系统架构图

```
┌─────────────────────────────────────────────────────────┐
│                      用户请求                           │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              CustomReActAgent                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │  TravelRuleBasedPlanner (规划器)                 │  │
│  │  - 意图识别：itinerary_planning / honeymoon /...│  │
│  │  - 任务分解：知识检索 → 搜索 → 天气 → 签证 → 预算│  │
│  └──────────────────────────────────────────────────┘  │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│                   ToolRegistry                          │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐    │
│  │ Destination  │ │ Weather      │ │ Budget       │    │
│  │ Search       │ │ Query        │ │ Calculator   │    │
│  └──────────────┘ └──────────────┘ └──────────────┘    │
│  ┌──────────────┐ ┌──────────────┐                    │
│  │ Visa Query   │ │ Knowledge    │                    │
│  │              │ │ Retrieval    │                    │
│  └──────────────┘ └──────────────┘                    │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              HybridRAGMemory                            │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐    │
│  │目的地指南    │ │ 签证政策     │ │ 旅行贴士     │    │
│  │ 6个城市      │ │ 6个国家      │ │ 实用技巧     │    │
│  └──────────────┘ └──────────────┘ └──────────────┘    │
│  ┌──────────────┐                                        │
│  │旅行案例      │                                        │
│  │ 5个真实案例  │                                        │
│  └──────────────┘                                        │
└─────────────────────────────────────────────────────────┘
```

### 执行流程

```mermaid
graph TD
    A[接收用户请求] --> B[知识库检索]
    B --> C[目的地搜索]
    C --> D[天气查询]
    D --> E[签证查询]
    E --> F[预算计算]
    F --> G[综合生成回答]

    B --> H[返回相关攻略]
    C --> I[返回景点/美食]
    D --> J[返回天气/穿衣]
    E --> K[返回签证政策]
    F --> L[返回费用明细]

    H --> G
    I --> G
    J --> G
    K --> G
    L --> G
```

---

## 🔧 核心组件详解

### 1. ReAct Agent (react.py)

**核心思想**：推理（Reasoning）+ 行动（Acting）循环

```python
class CustomReActAgent:
    def run(self, task: TaskContext) -> AgentResult:
        # 1. 从知识库检索相关信息
        memory_hits = self.memory.retrieve(task.instruction, top_k=5)

        # 2. 规划器生成执行计划
        plan = self.planner.build_plan(task)

        # 3. 循环执行：推理 → 行动 → 观察 → 反思
        for step_index in range(self.max_steps):
            action, action_input, thought = self.planner.next_action(...)
            if action == "finish":
                break

            observation = self.tools.invoke(action, action_input)
            reflection = self._reflect(action, observation)

            steps.append(AgentStep(
                thought=thought,      # 为什么要执行这个动作
                action=action,        # 执行什么动作
                action_input=action_input,  # 动作参数
                observation=observation,    # 观察结果
                reflection=reflection       # 反思总结
            ))

        # 4. 综合所有信息生成最终回答
        final_answer = self._compose_answer(...)
        return AgentResult(...)
```

**关键设计**：
- **Thought**: 解释为什么执行这个动作（可解释性）
- **Observation**: 工具返回的结构化数据
- **Reflection**: 对观察结果的总结和评估

---

### 2. 旅行规划器 (travel_planner.py)

**功能**：根据用户意图生成合理的执行计划

```python
class TravelRuleBasedPlanner:
    def infer_intent(self, task: TaskContext) -> str:
        """推断任务意图"""
        if "行程" in task.instruction or "规划" in task.instruction:
            return "itinerary_planning"
        if "蜜月" in task.instruction:
            return "honeymoon_planning"
        if "亲子" in task.instruction or "孩子" in task.instruction:
            return "family_travel"
        if "独自" in task.instruction or "solo" in task.instruction.lower():
            return "solo_travel"
        return "general_travel_advice"

    def next_action(self, task, step_index, history):
        """决定下一步行动"""
        if step_index == 0:
            return ("knowledge_retrieval", {...}, "先检索相关知识")
        if step_index == 1:
            return ("destination_search", {...}, "搜索目的地详细信息")
        if step_index == 2:
            return ("weather_query", {...}, "查询天气和最佳时间")
        if step_index == 3:
            return ("visa_query", {...}, "查询签证政策")
        if step_index == 4:
            return ("budget_calculator", {...}, "计算费用预算")
        return ("finish", {}, "已收集足够信息")
```

**设计亮点**：
- **意图识别**：根据关键词推断用户需求类型
- **顺序执行**：按逻辑顺序调用工具（先知识检索，后具体工具）
- **可扩展**：易于添加新的意图和动作

---

### 3. 混合 RAG 记忆系统 (hybrid_rag.py)

**功能**：从多源知识库中检索相关信息

```python
class HybridRAGMemory:
    def __init__(self):
        # 4个知识库源
        self.sources = {
            "destinations": self._load("destinations.json"),    # 目的地指南
            "visa_policies": self._load("visa_policies.json"),  # 签证政策
            "travel_tips": self._load("travel_tips.json"),      # 旅行贴士
            "travel_cases": self._load("travel_cases.json"),    # 旅行案例
        }

    def retrieve(self, query: str, top_k: int = 5):
        """关键词匹配检索"""
        tokens = self._tokenize(query)  # 分词
        hits = []

        # 遍历所有知识库
        for source, items in self.sources.items():
            for item in items:
                # 计算匹配分数
                score = self._score(tokens, item['content'].lower())
                if score > 0:
                    hits.append(MemoryHit(
                        source=source,
                        item_id=item['id'],
                        score=score,
                        content=item['content']
                    ))

        # 按分数排序，返回 top-k
        return sorted(hits, key=lambda x: x.score, reverse=True)[:top_k]
```

**检索策略**：
- **关键词匹配**：基于用户查询的关键词
- **多源融合**：同时检索4个知识库
- **打分排序**：根据匹配度排序

---

### 4. 工具系统 (tools/)

#### 4.1 目的地搜索工具

```python
class DestinationSearchTool(BaseTool):
    name = "destination_search"

    def invoke(self, args: dict) -> dict:
        destination = args.get("destination", "").lower()

        if "京都" in destination or "kyoto" in destination:
            return {
                "must_visit": [
                    {"name": "清水寺", "highlight": "世界遗产", "duration": "2-3小时"},
                    {"name": "金阁寺", "highlight": "贴满金箔", "duration": "1-2小时"},
                    # ...
                ],
                "food": [
                    {"name": "怀石料理", "price": "5000-15000日元"},
                    {"name": "抹茶甜点", "price": "500-1000日元"},
                    # ...
                ],
                "tips": [
                    "樱花季需提前预订",
                    "寺庙多下午5点关门",
                    # ...
                ]
            }
```

#### 4.2 预算计算工具

```python
class BudgetCalculatorTool(BaseTool):
    name = "budget_calculator"

    def invoke(self, args: dict) -> dict:
        destination = args["destination"]
        duration_days = args["duration_days"]
        travelers = args["travelers"]
        budget_level = args["budget_level"]  # budget / mid / comfort

        # 根据目的地和预算水平计算日均消费
        daily_rates = {
            "京都": {"budget": 500, "mid": 800, "comfort": 1200},
            "马尔代夫": {"budget": 1500, "mid": 3000, "comfort": 5000},
            # ...
        }

        daily_rate = daily_rates[destination][budget_level]

        # 计算各类费用
        breakdown = {
            "accommodation": {"total": daily_rate * 0.35 * duration_days * travelers},
            "food": {"total": daily_rate * 0.25 * duration_days * travelers},
            "transport": {"total": daily_rate * 0.20 * duration_days * travelers},
            # ...
        }

        return {
            "total_budget": sum(item["total"] for item in breakdown.values()),
            "breakdown": breakdown,
            "emergency_fund": total_budget * 0.15
        }
```

---

### 5. 评估体系 (eval/travel_evaluator.py)

**评估维度**（6个维度，总权重100%）：

| 维度 | 权重 | 评估内容 | 评分方法 |
|------|------|----------|----------|
| 任务完成率 | 25% | 是否回答了用户的所有问题 | 关键词匹配 |
| 工具使用准确性 | 15% | 是否正确调用了相关工具 | F1分数（精确率+召回率）|
| 信息准确性 | 20% | 检索的知识是否准确 | 知识库命中数 |
| 响应质量 | 15% | 回答是否结构化、易读 | 长度、格式、数字 |
| 推理能力 | 15% | 工具调用顺序是否合理 | 思考过程、逻辑性 |
| 实用性 | 10% | 建议是否有实际价值 | 具体性、可操作性 |

**评估结果示例**：

```json
{
  "total_tasks": 4,
  "pass_rate": 100.0,
  "average_scores": {
    "completion": 51.67,
    "tool_usage": 80.0,
    "accuracy": 90.0,
    "quality": 100.0,
    "reasoning": 100.0,
    "usefulness": 90.0,
    "total": 81.92
  },
  "grade": "良好 (B)",
  "tool_usage_stats": {
    "knowledge_retrieval": 4,
    "destination_search": 4,
    "weather_query": 4,
    "visa_query": 4,
    "budget_calculator": 4
  }
}
```

---

## 🚀 使用指南

### 安装依赖

```bash
# 基础安装
pip install -e .

# 完整安装（包含 LangGraph 和训练组件）
pip install -e .[agent,train,dev]
```

### 运行示例

```bash
# 运行演示任务（京都5天行程规划）
python -m travel_agent.main run-demo

# 运行评估
python -m travel_agent.main evaluate
```

### 自定义任务

编辑 `data/tasks/travel_tasks.jsonl`：

```json
{
  "instruction": "帮我规划巴黎5天4晚的行程...",
  "destination": "巴黎",
  "duration_days": 5,
  "budget": 15000,
  "travelers": 2,
  "travel_date": "2025-06-01",
  "preferences": ["文化", "美食", "艺术"],
  "expected_tools": ["destination_search", "weather_query", "budget_calculator"]
}
```

---

## 📁 项目结构

```
travel_agent/
├── src/travel_agent/
│   ├── agent/
│   │   ├── react.py                 # ReAct Agent 核心
│   │   ├── travel_planner.py        # 旅行专用规划器
│   │   └── planner.py               # 通用规划器（旧版）
│   ├── tools/
│   │   ├── destination_search_tool.py   # 目的地搜索
│   │   ├── weather_query_tool.py        # 天气查询
│   │   ├── budget_calculator_tool.py    # 预算计算
│   │   ├── visa_query_tool.py           # 签证查询
│   │   ├── kb_tool.py                   # 知识检索工具
│   │   └── registry.py                  # 工具注册表
│   ├── memory/
│   │   └── hybrid_rag.py             # 混合 RAG 记忆
│   ├── eval/
│   │   └── travel_evaluator.py       # 出行助手评估器
│   ├── schemas.py                    # Pydantic 数据模型
│   ├── config.py                     # 配置管理
│   └── main.py                       # 主程序入口
├── data/
│   ├── knowledge/
│   │   ├── destinations.json         # 目的地指南（6个城市）
│   │   ├── visa_policies.json        # 签证政策（6个国家）
│   │   ├── travel_tips.json          # 旅行贴士
│   │   └── travel_cases.json         # 旅行案例（5个案例）
│   └── tasks/
│       └── travel_tasks.jsonl        # 测试任务集
├── configs/
│   └── travel_agent.yaml            # 出行助手配置
├── pyproject.toml                    # 项目配置
└── README.md                         # 项目说明
```

---

## 💡 核心设计模式

### 1. 工具注册模式

```python
class ToolRegistry:
    def __init__(self, memory):
        # 集中管理所有工具
        tools = [
            KnowledgeRetrievalTool(memory=memory),
            DestinationSearchTool(),
            WeatherQueryTool(),
            BudgetCalculatorTool(),
            VisaQueryTool(),
        ]
        self.tools = {tool.name: tool for tool in tools}

    def invoke(self, tool_name: str, args: dict) -> dict:
        # 统一调用接口
        return self.tools[tool_name].invoke(args)
```

**优点**：
- 易于扩展新工具
- 统一的调用接口
- 工具解耦，便于测试

### 2. 策略模式

```python
# 不同类型的规划器
class RuleBasedPlanner:
    """通用规划器"""
    pass

class TravelRuleBasedPlanner:
    """旅行专用规划器"""
    pass

# Agent 可以灵活切换规划器
agent = CustomReActAgent(
    tools=tools,
    memory=memory,
    planner=TravelRuleBasedPlanner()  # 可替换
)
```

### 3. 模板方法模式

```python
class BaseTool:
    """工具基类"""
    name = ""
    description = ""

    def invoke(self, args: dict) -> dict:
        raise NotImplementedError
```

所有工具继承 `BaseTool`，实现 `invoke` 方法。

---

## 📊 性能优化建议

### 当前瓶颈

1. **检索精度**：基于关键词匹配，可能漏掉相关内容
2. **知识库规模**：仅覆盖6个城市、6个国家
3. **工具完整性**：缺少住宿搜索、行程规划等工具

### 优化方向

#### 短期（1-2周）

```python
# 1. 增加语义检索
from sentence_transformers import SentenceTransformer

class HybridRAGMemory:
    def __init__(self):
        self.embedder = SentenceTransformer('paraphrase-multilingual-MiniLM')
        self.embeddings = self._build_embeddings()

    def retrieve(self, query, top_k=5):
        # 向量检索 + 关键词检索融合
        vector_scores = self._vector_search(query)
        keyword_scores = self._keyword_search(query)
        return self._merge_and_rerank(vector_scores, keyword_scores)
```

#### 中期（1-2月）

```python
# 2. 接入真实 API
class AccommodationSearchTool(BaseTool):
    def invoke(self, args):
        # 调用 Booking API
        return booking_api.search_hotels(
            destination=args["destination"],
            check_in=args["check_in"],
            check_out=args["check_out"]
        )
```

#### 长期（3-6月）

```python
# 3. LLM 增强规划器
from langchain_openai import ChatOpenAI

class LLMPlanner:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4")

    def next_action(self, task, step_index, history):
        prompt = f"""
        当前任务：{task.instruction}
        已执行步骤：{history}
        请决定下一步行动：
        - 可用工具：{list(tool_registry.tools.keys())}
        - 请输出 JSON：{{"action": "...", "reasoning": "..."}}
        """
        response = self.llm.invoke(prompt)
        return self._parse_action(response)
```

---

## 🎓 学习价值

这个项目展示了以下核心技能：

### 1. AI Agent 开发
- ✅ ReAct 框架的完整实现
- ✅ 工具定义和调用机制
- ✅ 推理-行动循环设计
- ✅ 多工具协同工作流

### 2. RAG 系统设计
- ✅ 知识库结构设计
- ✅ 检索策略实现
- ✅ 上下文注入方法
- ✅ 混合检索架构

### 3. 系统评估
- ✅ 多维度评估指标设计
- ✅ 自动化评估流程
- ✅ 问题诊断能力
- ✅ 可复用评估框架

### 4. 工程实践
- ✅ 模块化架构设计
- ✅ Pydantic 数据验证
- ✅ 配置管理
- ✅ 可扩展性设计

---

## 🚀 扩展方向

### 垂域扩展

将此框架迁移到其他领域：

| 领域 | 知识库 | 工具集 |
|------|--------|--------|
| **医疗咨询** | 疾病知识、药物手册 | 症状分析、用药推荐 |
| **法律咨询** | 法条库、案例库 | 法条检索、案例分析 |
| **教育辅导** | 题库、知识点 | 习题推荐、薄弱点分析 |
| **职场助手** | 行业知识、面试题 | 简历优化、面试准备 |

### 技术升级

```python
# 1. LangGraph 集成
from langgraph.graph import StateGraph

workflow = StateGraph(AgentState)
workflow.add_node("planner", planner_node)
workflow.add_node("tool_executor", tool_node)
workflow.add_node("reflector", reflect_node)
workflow.add_edge("planner", "tool_executor")
workflow.add_edge("tool_executor", "reflector")

# 2. 记忆增强
from langchain.memory import ConversationBufferMemory

memory = ConversationBufferMemory(
    memory_key="chat_history",
    return_messages=True
)

# 3. 多模态支持
class MultimodalTravelAgent:
    def search_with_image(self, image):
        # 根据图片推荐目的地
        pass
```

---

## 📚 参考资料

### 核心论文
1. **ReAct**: "ReAct: Synergizing Reasoning and Acting in Language Models" (2022)
2. **RAG**: "Retrieval-Augmented Generation for Knowledge-Intensive NLP" (2020)
3. **Toolformer**: "Toolformer: Language Models Can Teach Themselves to Use Tools" (2023)

### 开源框架
- [LangChain](https://github.com/langchain-ai/langchain): LLM 应用开发框架
- [LangGraph](https://github.com/langchain-ai/langgraph): Agent 状态机框架
- [LlamaIndex](https://github.com/run-llama/llama_index): 数据框架 for LLM

### 相关项目
- [AutoGPT](https://github.com/Significant-Gravitas/AutoGPT): 自主 Agent
- [BabyAGI](https://github.com/yoheinakajima/babyagi): 任务驱动 Agent
- [CrewAI](https://github.com/joaomdmoura/crewAI): 多 Agent 协作框架

---

## ❓ FAQ

**Q1: 为什么选择 ReAct 而不是其他 Agent 框架？**

A: ReAct 的优势：
- ✅ 可解释性强：每步都有 thought、action、observation
- ✅ 易于调试：清晰的推理过程
- ✅ 轻量级：无需复杂的状态管理
- ✅ 适合垂域：规则+推理的混合模式

**Q2: 如何评估一个 Agent 的能力？**

A: 建议从多个维度评估：
1. **任务完成率**：是否解决了用户问题
2. **工具使用准确性**：是否正确调用工具
3. **信息质量**：检索的知识是否准确
4. **响应质量**：回答是否结构化、易读
5. **推理能力**：思考过程是否合理
6. **实用性**：建议是否有实际价值

**Q3: 如何扩展到新的领域？**

A: 三步走：
1. **定义工具**：实现领域专用工具（如医疗的 symptom_check）
2. **构建知识库**：准备领域知识（疾病、药物、案例）
3. **调整规划器**：实现领域特定的推理逻辑

**Q4: 如何提升检索精度？**

A: 多管齐下：
- 🎯 **语义检索**：使用嵌入模型（sentence-transformers）
- 🎯 **混合检索**：关键词 + 语义检索融合
- 🎯 **重排序**：使用 Cross-Encoder 重新排序
- 🎯 **知识图谱**：构建实体关系，增强推理

---

## 🎯 总结

这个出行助手项目是一个**完整的垂域 AI Agent 实践案例**，涵盖了：

✅ **完整的 Agent 开发流程**
✅ **实用的 RAG 系统设计**
✅ **科学的评估体系**
✅ **可扩展的架构设计**

无论是学习 Agent 开发、RAG 系统，还是垂域 AI 应用，这个项目都提供了宝贵的参考经验。

---

**Happy Coding! 🚀**

*项目地址：`d:\VSProjects\travel_agent`*
*作者：Claude Code*
*日期：2026-03-10*
