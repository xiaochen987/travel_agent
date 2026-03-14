# 🚀 大模型集成快速开始

## 5 分钟快速上手

### 步骤 1: 安装依赖

```bash
# 安装 LLM 相关依赖
pip install -r requirements-llm.txt

# 或者使用项目配置
pip install -e .[llm]
```

### 步骤 2: 配置 API Key

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，添加你的 API Key
# 推荐使用 OpenAI gpt-4o-mini（成本最低）
```

**`.env` 文件示例：**
```bash
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-api-key-here
OPENAI_MODEL=gpt-4o-mini
```

### 步骤 3: 运行示例

```bash
python examples/llm_intent_demo.py
```

### 步骤 4: 在代码中使用

```python
from travel_agent.agent.llm_planner import HybridTravelPlanner
from travel_agent.schemas import TaskContext

# 创建混合规划器（自动选择规则或 LLM）
planner = HybridTravelPlanner()

# 创建任务
task = TaskContext(
    instruction="帮我规划京都5天行程，包含文化和美食体验",
    destination="京都",
    duration_days=5,
    budget=8000,
)

# 识别意图
intent = planner.infer_intent(task)
print(f"识别意图: {intent}")

# 生成执行计划
plan = planner.build_plan(task)
print("执行计划:")
for i, step in enumerate(plan, 1):
    print(f"  {i}. {step}")
```

---

## 📊 三种规划器对比

| 特性 | 规则规划器 | LLM 规划器 | 混合规划器 |
|------|-----------|-----------|-----------|
| **速度** | ⚡ 最快 | 🐢 较慢 | ⚡ 快 |
| **成本** | 💰 免费 | 💸 需 API | 💰 较低 |
| **准确性** | 🎯 中等 | 🎯 最高 | 🎯 高 |
| **灵活性** | 📝 固定 | 🌟 最高 | 🌟 高 |
| **推荐场景** | 简单任务 | 复杂任务 | 生产环境 |

---

## 🎯 使用建议

### 选择 1: 快速原型（规则）

```python
from travel_agent.agent.travel_planner import TravelRuleBasedPlanner

planner = TravelRuleBasedPlanner()
intent = planner.infer_intent(task)
```

### 选择 2: 生产环境（混合，推荐）

```python
from travel_agent.agent.llm_planner import HybridTravelPlanner

planner = HybridTravelPlanner()
intent = planner.infer_intent(task)
```

### 选择 3: 高准确性（纯 LLM）

```python
from travel_agent.agent.llm_planner import TravelLLMPlanner

planner = TravelLLMPlanner(provider="openai", model="gpt-4o-mini")
intent = planner.infer_intent(task)
```

---

## 🔧 配置选项

### OpenAI（推荐）

```bash
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-xxx
OPENAI_MODEL=gpt-4o-mini  # 最经济
# OPENAI_MODEL=gpt-4o     # 更准确
```

### Anthropic Claude

```bash
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-xxx
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022
```

### 本地模型（免费）

```bash
# 1. 安装 Ollama
curl -fsSL https://ollama.com/install.sh | sh

# 2. 下载模型
ollama pull llama3.2

# 3. 配置
LLM_PROVIDER=local
LOCAL_MODEL_NAME=llama3.2
```

---

## 📝 支持的意图类型

| 意图类型 | 触发示例 |
|---------|---------|
| `itinerary_planning` | "规划京都行程"、"5天4晚旅游计划" |
| `budget_estimation` | "去冰岛大概多少钱"、"费用预算" |
| `honeymoon_planning` | "度蜜月"、"浪漫旅行" |
| `family_travel` | "带孩子去玩"、"亲子游" |
| `solo_travel` | "一个人旅行"、"独自游" |
| `general_travel_advice` | "旅行建议"、"去哪里玩好" |

---

## ❓ 常见问题

**Q: API 调用失败？**

A: 检查以下几点：
1. API Key 是否正确
2. 网络连接是否正常
3. 账户是否有余额
4. 模型名称是否正确

**Q: 如何降低成本？**

A: 使用混合规划器，常见场景自动使用规则匹配，减少 API 调用。

**Q: 支持自定义模型吗？**

A: 支持！通过配置 `OPENAI_API_BASE` 可以使用兼容 OpenAI API 的服务。

---

## 📚 更多资源

- 📖 [完整集成指南](docs/LLM_INTEGRATION_GUIDE.md)
- 💻 [示例代码](examples/llm_intent_demo.py)
- 🔧 [配置参考](.env.example)

---

**开始使用吧！🚀**
