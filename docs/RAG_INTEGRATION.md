# RAG 集成指南

本文档说明如何在 LangGraph Agent 中集成和使用不同类型的 RAG（检索增强生成）系统。

## 架构概览

```
┌─────────────────────────────────────────────────────────────┐
│                    LangGraph Agent                          │
│                                                             │
│  ┌────────┐    ┌────────┐    ┌──────┐    ┌───────┐        │
│  │ Intent │ -> │ Memory │ -> │ Plan │ -> │  Tool │ -> ... │
│  └────────┘    └────────┘    └──────┘    └───────┘        │
│                      │                                     │
│                      ▼                                     │
│              ┌──────────────┐                             │
│              │  RAG System  │                             │
│              └──────────────┘                             │
└─────────────────────────────────────────────────────────────┘
```

## 支持的 RAG 实现

### 1. HybridRAGMemory (默认)

**特点：**
- ✅ 轻量级，无需额外依赖
- ✅ 启动快速，适合开发测试
- ✅ 支持中英文分词
- ❌ 仅基于关键词匹配，语义理解能力有限

**使用方式：**

```python
from travel_agent.memory.hybrid_rag import HybridRAGMemory

memory = HybridRAGMemory()
results = memory.retrieve("虹桥机场供需紧张", top_k=5)
```

**原理：**
- 基于 token 匹配打分
- 支持中英文分词（2-4 gram）
- 支持同义词扩展

---

### 2. VectorRAGMemory (向量检索)

**特点：**
- ✅ 语义理解能力强
- ✅ 支持模糊查询
- ⚠️ 需要嵌入模型（OpenAI API 或本地模型）
- ⚠️ 首次加载需要编码知识库

#### 2.1 使用 OpenAI embeddings

```python
from travel_agent.memory.vector_rag import VectorRAGMemory
import os

# 设置 API key
os.environ["OPENAI_API_KEY"] = "your-api-key"

memory = VectorRAGMemory(
    embed_model="text-embedding-3-small",  # 或 text-embedding-3-large
    dimension=1536
)

results = memory.retrieve("虹桥机场供需紧张", top_k=5)
```

**安装依赖：**
```bash
pip install openai numpy
```

**优点：**
- 质量最高的嵌入
- 支持多语言
- API 简单

**缺点：**
- 需要 API key
- 有调用成本

#### 2.2 使用本地模型

```python
from travel_agent.memory.vector_rag import VectorRAGMemory

memory = VectorRAGMemory(
    embed_model="paraphrase-multilingual-MiniLM-L12-v2",  # 支持中文
    dimension=384
)

results = memory.retrieve("虹桥机场供需紧张", top_k=5)
```

**安装依赖：**
```bash
pip install sentence-transformers numpy
```

**推荐模型：**
- `paraphrase-multilingual-MiniLM-L12-v2` - 轻量级，支持中文
- `paraphrase-multilingual-mpnet-base-v2` - 更高质量，稍慢
- `text-embedding-ada-002` - OpenAI 兼容格式

**优点：**
- 完全免费
- 数据隐私保护
- 无网络延迟

**缺点：**
- 首次加载需要下载模型
- 需要一定的内存和计算资源

---

## 在 LangGraph Agent 中使用

### 方式 1: 直接替换 Memory 类

```python
from travel_agent.agent.langgraph_agent import LangGraphReActAgent
from travel_agent.memory.vector_rag import VectorRAGMemory
from travel_agent.tools.registry import ToolRegistry
from travel_agent.schemas import TaskContext

# 创建向量 RAG 记忆
memory = VectorRAGMemory(
    embed_model="paraphrase-multilingual-MiniLM-L12-v2"
)

# 创建 Agent
tools = ToolRegistry(memory=memory)
agent = LangGraphReActAgent(
    tools=tools,
    memory=memory,
    max_steps=6
)

# 运行
task = TaskContext(
    instruction="分析虹桥机场18点的供需情况",
    city="Shanghai",
    region="Hongqiao Airport",
    date="2024-03-15",
    hour=18
)

result = agent.run(task)
print(result.final_answer)
```

### 方式 2: 使用配置文件

在 `config/agent.yaml` 中添加：

```yaml
rag:
  type: "vector"  # 或 "hybrid"
  vector:
    embed_model: "paraphrase-multilingual-MiniLM-L12-v2"
    dimension: 384
    top_k: 5
```

然后修改 Agent 初始化代码：

```python
cfg = load_yaml(CONFIG_DIR / "agent.yaml")
rag_cfg = cfg.get("rag", {})

if rag_cfg.get("type") == "vector":
    memory = VectorRAGMemory(**rag_cfg["vector"])
else:
    memory = HybridRAGMemory()
```

---

## 知识库格式

知识库文件位于 `data/knowledge/` 目录：

```
data/knowledge/
├── business_rules.json      # 业务规则
├── historical_cases.json    # 历史案例
└── metric_definitions.json  # 指标定义
```

### JSON 格式示例

```json
[
  {
    "id": "rule_001",
    "title": "供需紧张应对策略",
    "content": "当供需缺口 > 1.15 时，建议启动动态加价策略..."
  },
  {
    "id": "case_001",
    "title": "虹桥机场暴雨应对案例",
    "content": "2024-03-15 虹桥机场遭遇暴雨，取消率飙升至 18%..."
  }
]
```

---

## 运行演示

### 1. 测试默认 RAG (关键词匹配)

```bash
python examples/rag_demo.py --mode hybrid
```

### 2. 测试向量 RAG (OpenAI)

```bash
export OPENAI_API_KEY="your-api-key"
python examples/rag_demo.py --mode vector-openai
```

### 3. 测试向量 RAG (本地模型)

```bash
pip install sentence-transformers
python examples/rag_demo.py --mode vector-local
```

### 4. 在 Agent 中使用 RAG

```bash
python examples/rag_demo.py --mode agent
```

### 5. 对比不同 RAG 方法

```bash
python examples/rag_demo.py --mode compare
```

---

## 性能对比

| 方法 | 检索质量 | 速度 | 成本 | 推荐场景 |
|------|---------|------|------|---------|
| HybridRAGMemory | ⭐⭐ | ⭐⭐⭐⭐⭐ | 免费 | 开发测试 |
| VectorRAGMemory (本地) | ⭐⭐⭐⭐ | ⭐⭐⭐ | 免费 | 生产环境 |
| VectorRAGMemory (OpenAI) | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | 付费 | 高质量要求 |

---

## 进阶配置

### 自定义嵌入模型

```python
from travel_agent.memory.vector_rag import VectorRAGMemory

# 使用 HuggingFace 模型
memory = VectorRAGMemory(
    embed_model="BAAI/bge-large-zh-v1.5",  # 中文优化模型
    dimension=1024
)
```

### 添加实时知识

```python
# 在会话中动态添加知识
memory.add_session_note("用户偏好：不推荐加价超过 20% 的策略")

# 后续检索时会包含这条笔记
results = memory.retrieve("推荐策略", top_k=5)
```

### 与 LangChain 集成

如果需要使用 LangChain 的向量存储：

```python
from langchain.vectorstores import FAISS
from langchain.embeddings import OpenAIEmbeddings
from travel_agent.memory.vector_rag import VectorRAGMemory

# 使用 LangChain embeddings
class LangChainRAGMemory(VectorRAGMemory):
    def _embed_batch(self, texts):
        from langchain.embeddings import OpenAIEmbeddings
        embeddings = OpenAIEmbeddings()
        vectors = embeddings.embed_documents(texts)
        return [np.array(v) for v in vectors]
```

---

## 常见问题

### Q: 如何选择 RAG 类型？

**A:**
- 开发阶段：使用 `HybridRAGMemory`（快速启动）
- 生产环境：使用 `VectorRAGMemory` + 本地模型（平衡性能和质量）
- 高质量要求：使用 `VectorRAGMemory` + OpenAI embeddings

### Q: 向量 RAG 首次加载很慢？

**A:** 可以预先计算并保存向量：

```python
# 首次加载后保存
import pickle

memory = VectorRAGMemory()
with open("embeddings.pkl", "wb") as f:
    pickle.dump(memory.embeddings, f)

# 后续直接加载
with open("embeddings.pkl", "rb") as f:
    memory.embeddings = pickle.load(f)
```

### Q: 如何提高检索准确率？

**A:**
1. 使用更高质量的嵌入模型
2. 增加 top_k 参数
3. 优化知识库内容质量
4. 使用混合检索（关键词 + 向量）

---

## 相关文件

- [HybridRAGMemory](../src/travel_agent/memory/hybrid_rag.py) - 关键词匹配实现
- [VectorRAGMemory](../src/travel_agent/memory/vector_rag.py) - 向量检索实现
- [memory_node](../src/travel_agent/agent/langgraph_nodes.py#L29) - LangGraph 记忆节点
- [RAG 演示](../examples/rag_demo.py) - 完整使用示例
