# 🌏 出行建议助手 (Travel Planning Agent)

> 基于 ReAct + 混合 RAG 的垂域 AI 助手 | 6维度评估体系 | 完整工程实践

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![Pydantic](https://img.shields.io/badge/Pydantic-2.0%2B-green)](https://docs.pydantic.dev/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## ✨ 核心功能

- 🌐 **美观的 Web 界面** - 现代化 UI，一键启动
- 🗺️ **智能行程规划** - 景点、美食、隐藏打卡地推荐
- 🌤️ **天气查询** - 多日天气预报、穿衣建议
- 💰 **费用预算** - 自动计算住宿、餐饮、交通费用
- 🛂 **签证查询** - 各国签证政策、办理流程
- 📚 **知识库检索** - 目的地攻略、旅行贴士、真实案例

---

## 🚀 快速开始

### 安装

```bash
# 基础安装
pip install -e .

# 包含 Web UI
pip install -e .[web]

# 完整安装（包含 LangGraph）
pip install -e .[agent,web]
```

### 🌐 启动 Web 界面（推荐）

```bash
# 方法1：使用启动脚本（推荐）
python scripts/run_web.py

# Windows 用户
scripts\web.bat

# Linux/Mac 用户
bash scripts/web.sh

# 方法2：直接使用 streamlit
streamlit run src/travel_agent/web/app.py
```

启动后会自动打开浏览器访问 **http://localhost:8501**

### 💻 命令行使用

```bash
# 运行演示任务（京都5天行程规划）
python -m travel_agent.main run-demo

# 评估助手能力
python -m travel_agent.main evaluate
```

---

## 📊 评估结果

| 维度 | 得分 | 说明 |
|------|------|------|
| 响应质量 | 100/100 | ⭐ 结构化输出，内容丰富 |
| 推理能力 | 100/100 | ⭐ 工具调用顺序合理 |
| 实用性 | 90/100 | ⭐ 建议具体可行 |
| 信息准确性 | 90/100 | ⭐ 知识库命中率高 |
| 工具使用 | 80/100 | ✅ 正确调用相关工具 |
| 任务完成率 | 51.67/100 | ⚠️ 缺少住宿搜索工具 |
| **综合评分** | **81.92/100** | **良好 (B)** |

---

## 🏗️ 技术架构

```
用户请求
    ↓
ReAct Agent (推理-行动循环)
    ↓
┌─────────────────────────────────┐
│  Tool Registry (工具注册表)      │
│  ├─ Destination Search          │
│  ├─ Weather Query               │
│  ├─ Budget Calculator           │
│  ├─ Visa Query                  │
│  └─ Knowledge Retrieval         │
└─────────────────────────────────┘
    ↓
┌─────────────────────────────────┐
│  Hybrid RAG Memory              │
│  ├─ 目的地指南 (6个城市)         │
│  ├─ 签证政策 (6个国家)           │
│  ├─ 旅行贴士                     │
│  └─ 真实案例 (5个)              │
└─────────────────────────────────┘
```

---

## 📁 项目结构

```
travel_agent/
├── src/travel_agent/
│   ├── agent/           # Agent 核心逻辑
│   ├── tools/           # 工具实现
│   ├── memory/          # RAG 记忆系统
│   ├── eval/            # 评估框架
│   └── main.py          # 主程序
├── data/
│   ├── knowledge/       # 知识库
│   └── tasks/           # 测试任务
├── configs/             # 配置文件
├── docs/                # 文档
└── README.md
```

---

## 💡 核心特性

### 1. ReAct Agent 框架
- **推理-行动循环**: Thought → Action → Observation → Reflection
- **可解释性**: 每步都有清晰的思考过程
- **工具协同**: 5个专用工具无缝协作

### 2. 混合 RAG 系统
- **多源检索**: 目的地攻略、签证政策、旅行贴士、案例
- **关键词匹配**: 基于分词和 N-gram 的智能检索
- **Top-K 排序**: 返回最相关的知识

### 3. 6维度评估体系
- 任务完成率 (25%)
- 工具使用准确性 (15%)
- 信息准确性 (20%)
- 响应质量 (15%)
- 推理能力 (15%)
- 实用性 (10%)

---

## 🎯 使用示例

```python
from travel_agent.agent.react import CustomReActAgent
from travel_agent.memory.hybrid_rag import HybridRAGMemory
from travel_agent.tools.registry import ToolRegistry
from travel_agent.schemas import TaskContext

# 初始化 Agent
memory = HybridRAGMemory()
tools = ToolRegistry(memory=memory)
agent = CustomReActAgent(tools=tools, memory=memory)

# 创建任务
task = TaskContext(
    instruction="帮我规划京都5天4晚行程，预算8000元",
    destination="京都",
    duration_days=5,
    budget=8000,
    travelers=1,
    travel_date="2025-03-15",
    preferences=["文化", "美食", "摄影"]
)

# 执行任务
result = agent.run(task)

# 输出结果
print(result.final_answer)
```

---

## 📚 知识库覆盖

### 目的地指南 (6个城市)
- 🇯🇵 日本京都 - 古都文化、樱花、红叶
- 🇫🇷 法国巴黎 - 浪漫之都、艺术殿堂
- 🇲🇻 马尔代夫 - 蜜月圣地、海岛度假
- 🇨🇳 中国三亚 - 热带海滨、度假胜地
- 🇮🇸 冰岛 - 极光、冰川、火山
- 🇨🇳 中国成都 - 美食、熊猫、慢生活

### 签证政策 (6个国家)
- 日本、申根、泰国、新加坡、美国、韩国

---

## 📖 详细文档

完整技术文档请查看：[docs/PROJECT_GUIDE.md](docs/PROJECT_GUIDE.md)

- [技术架构详解](docs/PROJECT_GUIDE.md#技术架构)
- [核心组件解析](docs/PROJECT_GUIDE.md#核心组件详解)
- [评估体系说明](docs/PROJECT_GUIDE.md#评估体系)
- [Web UI 使用指南](docs/WEB_UI.md) - **新增**
- [扩展开发指南](docs/PROJECT_GUIDE.md#扩展方向)

---

## 🎓 学习价值

这个项目适合学习：

- ✅ **AI Agent 开发** - ReAct 框架完整实现
- ✅ **RAG 系统设计** - 混合检索架构
- ✅ **工具定义与调用** - 5个专用工具
- ✅ **评估体系设计** - 6维度评估框架
- ✅ **工程实践** - 模块化、可扩展架构

---

## 🚀 未来计划

- [ ] 增加住宿搜索工具
- [ ] 语义检索增强（向量数据库）
- [ ] LLM 增强规划器
- [ ] 多模态支持（图片推荐）
- [ ] 实时 API 集成（天气、签证）

---

## 📄 License

MIT License

---

## 🙏 致谢

本项目基于以下开源项目：
- [LangChain](https://github.com/langchain-ai/langchain)
- [Pydantic](https://github.com/pydantic/pydantic)

---

**Happy Coding! 🚀**

*Made with ❤️ by Claude Code*
