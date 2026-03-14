# 🤖 大模型集成指南

> 如何在出行助手项目中使用 LLM 进行意图识别和规划

---

## 📋 目录

1. [快速开始](#快速开始)
2. [配置说明](#配置说明)
3. [使用方法](#使用方法)
4. [代码示例](#代码示例)
5. [最佳实践](#最佳实践)
6. [常见问题](#常见问题)

---

## 🚀 快速开始

### 1. 安装依赖

```bash
# 安装 LLM 相关依赖
pip install -e .[llm]

# 或者安装所有依赖（推荐）
pip install -e .[all]
```

### 2. 配置 API Key

复制环境变量模板：

```bash
cp .env.example .env
```

编辑 `.env` 文件，添加你的 API Key：

```bash
# OpenAI（推荐）
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-api-key-here
OPENAI_MODEL=gpt-4o-mini

# 或使用 Anthropic Claude
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-your-api-key-here

# 或使用本地模型（Ollama）
LLM_PROVIDER=local
LOCAL_MODEL_NAME=llama3.2
```

### 3. 运行示例

```bash
python examples/llm_intent_demo.py
```

---

## ⚙️ 配置说明

### 支持的 LLM 提供商

| 提供商 | 说明 | 模型示例 |
|--------|------|----------|
| **OpenAI** | 最常用的选择 | gpt-4o-mini, gpt-4o |
| **Anthropic** | Claude 系列 | claude-3-5-sonnet-20241022 |
| **Azure** | Azure OpenAI | gpt-4 |
| **Local** | 本地模型（Ollama） | llama3.2, qwen2.5 |

### 环境变量详解

```bash
# 选择提供商
LLM_PROVIDER=openai

# OpenAI 配置
OPENAI_API_KEY=sk-xxx                    # 必需：API Key
OPENAI_API_BASE=https://api.openai.com/v1 # 可选：自定义端点
OPENAI_MODEL=gpt-4o-mini                 # 可选：模型名称

# Anthropic 配置
ANTHROPIC_API_KEY=sk-ant-xxx             # 必需：API Key
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022

# 本地模型配置
LOCAL_MODEL_BASE_URL=http://localhost:11434  # Ollama 地址
LOCAL_MODEL_NAME=llama3.2                     # 模型名称

# 意图识别配置
INTENT_RECOGNITION_METHOD=llm              # 可选: rule, llm, hybrid
INTENT_RECOGNITION_TEMPERATURE=0.0         # 温度（0-1，越低越确定）
```

---

## 📖 使用方法

### 方式 1：使用 LLM 规划器

```python
from travel_agent.agent.llm_planner import TravelLLMPlanner
from travel_agent.schemas import TaskContext

# 创建 LLM 规划器
planner = TravelLLMPlanner(
    provider="openai",
    model="gpt-4o-mini",
    temperature=0.0,
)

# 创建任务
task = TaskContext(
    instruction="帮我规划京都5天行程",
    destination="京都",
    duration_days=5,
    budget=8000,
)

# 识别意图
intent = planner.infer_intent(task)
print(f"识别意图: {intent}")

# 生成计划
plan = planner.build_plan(task)
print(f"执行计划: {plan}")
```

### 方式 2：使用混合规划器（推荐）

```python
from travel_agent.agent.llm_planner import HybridTravelPlanner
from travel_agent.schemas import TaskContext

# 创建混合规划器（规则 + LLM）
planner = HybridTravelPlanner()

# 使用方法与 LLM 规划器相同
intent = planner.infer_intent(task)
```

**混合规划器的优势**：
- ✅ 先尝试规则匹配（快速、免费）
- ✅ 规则无法确定时使用 LLM（准确、灵活）
- ✅ 兼顾性能和准确性

### 方式 3：在 LangGraph 中使用

更新 `langgraph_nodes.py` 的意图节点：

```python
def intent_node(state: dict, config: dict) -> dict:
    """意图识别节点（使用 LLM）"""
    from travel_agent.schemas import TaskContext
    from travel_agent.agent.llm_planner import HybridTravelPlanner

    task_dict = state["task"]
    task = TaskContext(**task_dict)

    # 使用混合规划器
    planner = HybridTravelPlanner()
    intent = planner.infer_intent(task)

    return {
        "intent": intent,
        "step_count": 0,
        "status": "running"
    }
```

---

## 💻 代码示例

### 示例 1：意图识别对比

```python
from travel_agent.agent.travel_planner import TravelRuleBasedPlanner
from travel_agent.agent.llm_planner import TravelLLMPlanner
from travel_agent.schemas import TaskContext

task = TaskContext(
    instruction="我和爱人想去马尔代夫度蜜月",
    destination="马尔代夫"
)

# 规则方法
rule_planner = TravelRuleBasedPlanner()
rule_intent = rule_planner.infer_intent(task)
# 输出: honeymoon_planning

# LLM 方法
llm_planner = TravelLLMPlanner()
llm_intent = llm_planner.infer_intent(task)
# 输出: honeymoon_planning (附带推理过程和置信度)
```

### 示例 2：动态计划生成

```python
planner = TravelLLMPlanner()

task = TaskContext(
    instruction="带3岁孩子去成都玩，推荐亲子活动",
    destination="成都",
    duration_days=5,
    travelers=2,  # 父母
    preferences=["亲子", "休闲"]
)

# LLM 会根据场景生成定制化的计划
plan = planner.build_plan(task)

# 示例输出：
# [
#   "检索成都亲子旅行相关信息",
#   "查询成都天气和最佳旅行时间",
#   "搜索适合3岁儿童的景点和活动",
#   "查询亲子友好型住宿和餐厅",
#   "计算家庭旅行的费用预算",
#   "提供带娃旅行的实用建议",
#   "生成最终亲子旅行方案"
# ]
```

### 示例 3：智能动作决策

```python
planner = TravelLLMPlanner()

task = TaskContext(
    instruction="我想知道去三亚一周大概要花多少钱",
    destination="三亚",
    duration_days=7,
    budget=0,  # 用户想知道费用
)

history = []

# 第一步：LLM 会直接调用预算计算工具
action, action_input, thought = planner.next_action(
    task,
    step_index=0,
    history=history
)

# 输出类似：
# action: "budget_calculator"
# thought: "用户明确询问费用，直接计算预算"
# action_input: {"destination": "三亚", "duration_days": 7, ...}
```

---

## 🎯 最佳实践

### 1. 选择合适的提供商

| 场景 | 推荐提供商 | 理由 |
|------|-----------|------|
| 生产环境 | OpenAI gpt-4o-mini | 成本低、速度快 |
| 高准确性 | OpenAI gpt-4o | 准确性最高 |
| 隐私要求 | Local (Ollama) | 数据不出本地 |
| 中文优化 | Anthropic Claude | 中文理解好 |

### 2. 温度参数设置

```python
# 意图识别：使用低温度（更确定）
planner = TravelLLMPlanner(temperature=0.0)

# 创意规划：使用较高温度（更灵活）
planner = TravelLLMPlanner(temperature=0.7)
```

### 3. 成本优化

```python
# 使用混合规划器减少 API 调用
planner = HybridTravelPlanner()

# 对于常见场景，规则匹配即可，无需调用 LLM
# 只有复杂场景才会使用 LLM
```

### 4. 错误处理

```python
from travel_agent.agent.llm_planner import TravelLLMPlanner, HybridTravelPlanner

try:
    llm_planner = TravelLLMPlanner(provider="openai")
    intent = llm_planner.infer_intent(task)
except Exception as e:
    print(f"LLM 调用失败: {e}")
    # 回退到规则方法
    from travel_agent.agent.travel_planner import TravelRuleBasedPlanner
    rule_planner = TravelRuleBasedPlanner()
    intent = rule_planner.infer_intent(task)
```

---

## ❓ 常见问题

### Q1: 如何选择合适的模型？

**A:**

- **gpt-4o-mini**（推荐）：成本最低，速度快，适合大多数场景
- **gpt-4o**：复杂任务，需要更高的准确性
- **claude-3-5-sonnet**：中文理解好，长文本处理能力强
- **llama3.2**（本地）：免费，需要较好的硬件

### Q2: API 调用失败怎么办？

**A:**

1. 检查 API Key 是否正确
2. 检查网络连接
3. 查看错误信息：
   ```python
   import os
   os.environ["LANGCHAIN_TRACING_V2"] = "true"  # 启用调试
   ```
4. 使用混合规划器自动回退

### Q3: 如何降低成本？

**A:**

1. 使用混合规划器（减少 API 调用）
2. 选择 gpt-4o-mini 而非 gpt-4o
3. 设置较低的温度（减少重试）
4. 缓存常见场景的结果

### Q4: 本地模型需要什么配置？

**A:**

```bash
# 安装 Ollama
curl -fsSL https://ollama.com/install.sh | sh

# 下载模型
ollama pull llama3.2

# 运行示例
python examples/llm_intent_demo.py
```

硬件要求：
- CPU: 4 核心以上
- RAM: 8GB 以上
- GPU: 可选，加速推理

### Q5: 如何扩展支持新的意图？

**A:**

编辑 `llm_planner.py` 中的 `IntentClassification`：

```python
class IntentClassification(BaseModel):
    intent: str = Field(
        enum=[
            "itinerary_planning",
            "budget_estimation",
            "honeymoon_planning",
            "family_travel",
            "solo_travel",
            "general_travel_advice",
            "your_new_intent",  # 添加新意图
        ]
    )
```

---

## 📚 进阶话题

### 1. 自定义提示词

```python
class CustomLLMPlanner(TravelLLMPlanner):
    def _build_intent_prompt(self, task):
        # 自定义提示词
        return f"""你是旅行专家...
        ...
        """
```

### 2. 结构化输出

LLM 可以输出结构化数据（JSON），便于程序处理：

```python
from pydantic import BaseModel, Field

class IntentResult(BaseModel):
    intent: str
    confidence: float
    reasoning: str

result = llm_planner.infer_intent(task, return_structured=True)
```

### 3. 流式输出

对于长时间运行的 LLM 调用，可以使用流式输出：

```python
for chunk in llm_planner.stream(task):
    print(chunk, end="")
```

---

## 🚀 下一步

- [ ] 在生产环境中使用 LLM 规划器
- [ ] 收集用户反馈，优化提示词
- [ ] 实现意图识别的评估和监控
- [ ] 探索多模态输入（图片、语音）

---

**祝你使用愉快！🎉**
