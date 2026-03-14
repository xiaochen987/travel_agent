# Qwen RAG系统使用指南

## 概述

本系统使用Qwen3系列模型的Embedding和Reranker功能，实现了一个高性能的混合RAG（检索增强生成）系统。

### 系统架构

```
查询 → 关键词检索 ──┐
       向量检索   ──┼→ 合并去重 → Reranker → 最终结果
       会话记忆   ──┘
```

### 核心组件

1. **QwenEmbeddingModel**: 使用Qwen模型生成文本embeddings
2. **QwenReranker**: 使用Qwen模型对检索结果进行智能重排序
3. **QwenHybridRAGMemory**: 整合的混合RAG系统

## 安装依赖

```bash
# 基础依赖
pip install torch transformers numpy

# 可选：CUDA加速（如果有NVIDIA GPU）
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

## 基础使用

### 1. 快速开始

```python
from travel_agent.memory.qwen_rag import QwenHybridRAGMemory

# 初始化系统
rag = QwenHybridRAGMemory(
    embedding_model="Qwen/Qwen2.5-7B-Instruct",
    reranker_model="Qwen/Qwen2.5-7B-Instruct",
    enable_rerank=True,  # 启用reranker
)

# 检索
results = rag.retrieve("日本旅游签证需要什么材料？", top_k=5)

for hit in results:
    print(f"[{hit.source}] Score: {hit.score:.3f}")
    print(f"Content: {hit.content[:100]}...")
    print("-" * 50)
```

### 2. 仅使用Embedding（更快）

```python
# 禁用reranker以提高速度
rag = QwenHybridRAGMemory(
    embedding_model="Qwen/Qwen2.5-7B-Instruct",
    enable_rerank=False,  # 关闭reranker
)
```

### 3. CPU模式

```python
# 强制使用CPU（适合没有GPU的环境）
rag = QwenHybridRAGMemory(
    embedding_model="Qwen/Qwen2.5-7B-Instruct",
    device="cpu",
)
```

## 模型选择

### Embedding模型

| 模型 | 特点 | 适用场景 |
|------|------|----------|
| `Qwen/Qwen2.5-7B-Instruct` | 通用性强，中英文平衡 | 通用场景 |
| `Qwen/Qwen-7B-Chat` | 中文优化 | 中文为主的场景 |
| `Qwen/Qwen2.5-14B-Instruct` | 更强能力 | 需要更高精度 |

### Reranker模型

建议使用与embedding相同的模型，或使用更大的模型以获得更好的排序效果。

```python
# 使用更大的模型作为reranker
rag = QwenHybridRAGMemory(
    embedding_model="Qwen/Qwen2.5-7B-Instruct",  # 较小的模型用于embedding
    reranker_model="Qwen/Qwen2.5-14B-Instruct",   # 更大的模型用于rerank
)
```

## 性能优化

### 1. 批量处理

```python
# 添加多个会话笔记
notes = [
    "用户喜欢日本料理",
    "用户计划下个月去欧洲",
    "用户对历史文化感兴趣",
]

for note in notes:
    rag.add_session_note(note)
```

### 2. 缓存Embeddings

系统会自动缓存生成的embeddings，无需重复计算。

### 3. GPU加速

```python
# 自动检测GPU
rag = QwenHybridRAGMemory(
    device="cuda" if torch.cuda.is_available() else "cpu",
)
```

## 与原有系统集成

### 替换现有的RAG系统

```python
# 原有代码
from travel_agent.memory.hybrid_rag import HybridRAGMemory
rag = HybridRAGMemory()

# 替换为Qwen版本
from travel_agent.memory.qwen_rag import QwenHybridRAGMemory
rag = QwenHybridRAGMemory()
```

API保持兼容，无需修改其他代码。

## 配置示例

### 开发环境（CPU）

```python
config = {
    "embedding_model": "Qwen/Qwen2.5-3B-Instruct",  # 较小模型
    "reranker_model": "Qwen/Qwen2.5-3B-Instruct",
    "device": "cpu",
    "enable_rerank": True,
}
```

### 生产环境（GPU）

```python
config = {
    "embedding_model": "Qwen/Qwen2.5-7B-Instruct",
    "reranker_model": "Qwen/Qwen2.5-14B-Instruct",
    "device": "cuda",
    "enable_rerank": True,
}
```

### 高性能环境（多GPU）

```python
config = {
    "embedding_model": "Qwen/Qwen2.5-14B-Instruct",
    "reranker_model": "Qwen/Qwen2.5-32B-Instruct",
    "device": "cuda:0",  # 指定GPU
    "enable_rerank": True,
}
```

## 高级功能

### 自定义知识库路径

```python
from pathlib import Path

rag = QwenHybridRAGMemory(
    base_dir=Path("/custom/knowledge/path"),
)
```

### 动态添加文档

```python
# 添加实时内容
rag.add_session_note("用户刚刚询问了关于泰国签证的问题")

# 这些内容会立即参与检索
results = rag.retrieve("签证")
```

## 常见问题

### Q: 模型加载很慢怎么办？

A: 首次加载需要下载模型，之后会自动缓存。也可以手动下载模型到本地：

```python
rag = QwenHybridRAGMemory(
    embedding_model="/path/to/local/qwen2.5-7b",  # 本地路径
)
```

### Q: 内存不足怎么办？

A: 使用更小的模型或降低batch size：

```python
# 使用3B模型
rag = QwenHybridRAGMemory(
    embedding_model="Qwen/Qwen2.5-3B-Instruct",
)
```

### Q: 如何提高检索精度？

A: 启用reranker并使用更大的模型：

```python
rag = QwenHybridRAGMemory(
    embedding_model="Qwen/Qwen2.5-7B-Instruct",
    reranker_model="Qwen/Qwen2.5-32B-Instruct",  # 更大的reranker
    enable_rerank=True,
)
```

## 性能对比

| 方法 | 精度 | 速度 | 内存占用 |
|------|------|------|----------|
| 关键词检索 | ★★☆☆☆ | ★★★★★ | ★☆☆☆☆ |
| 向量检索 | ★★★☆☆ | ★★★★☆ | ★★★☆☆ |
| Qwen Embedding | ★★★★☆ | ★★★☆☆ | ★★★★☆ |
| Qwen + Reranker | ★★★★★ | ★★☆☆☆ | ★★★★★ |

建议：
- 开发/测试：使用embedding only（速度快）
- 生产环境：使用embedding + reranker（精度高）

## 下一步

- [ ] 添加向量数据库支持（FAISS/Milvus）
- [ ] 支持分布式推理
- [ ] 添加模型量化
- [ ] 实现增量更新
