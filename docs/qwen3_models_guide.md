# Qwen3 Embedding 和 Reranker 模型使用指南

## 官方模型

### Qwen3-Embedding 模型

| 模型名称 | 参数量 | 用途 | 链接 |
|---------|--------|------|------|
| `Qwen/Qwen3-Embedding-8B` | 8B | 生产环境推荐 | [HuggingFace](https://huggingface.co/Qwen/Qwen3-Embedding-8B) |
| `Qwen/Qwen3-Embedding-0.6B` | 0.6B | 轻量级/开发测试 | [HuggingFace](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B-GGUF) |

### Qwen3-Reranker 模型

| 模型名称 | 参数量 | 用途 | 链接 |
|---------|--------|------|------|
| `Qwen/Qwen3-Reranker-8B` | 8B | 生产环境推荐 | [HuggingFace](https://huggingface.co/Qwen/Qwen3-Reranker-8B) |
| `Qwen/Qwen3-Reranker-0.6B` | 0.6B | 轻量级/开发测试 | [ModelScope](https://www.modelscope.cn/models/Qwen/Qwen3-Reranker-0.6B) |

## 快速开始

### 1. 安装依赖

```bash
pip install torch transformers numpy
```

### 2. 基础使用

```python
from travel_agent.memory.qwen_rag import Qwen3HybridRAGMemory

# 初始化系统（使用官方Qwen3模型）
rag = Qwen3HybridRAGMemory(
    embedding_model="Qwen/Qwen3-Embedding-8B",
    reranker_model="Qwen/Qwen3-Reranker-8B",
    enable_rerank=True,
)

# 检索
results = rag.retrieve("日本旅游签证需要什么材料？", top_k=5)

for hit in results:
    print(f"[{hit.source}] Score: {hit.score:.3f}")
    print(f"Content: {hit.content[:100]}...")
```

### 3. 仅使用Embedding（更快）

```python
# 禁用reranker以提高速度
rag = Qwen3HybridRAGMemory(
    embedding_model="Qwen/Qwen3-Embedding-8B",
    enable_rerank=False,
)
```

### 4. 轻量级模型（适合开发/测试）

```python
# 使用0.6B轻量级模型
rag = Qwen3HybridRAGMemory(
    embedding_model="Qwen/Qwen3-Embedding-0.6B",
    reranker_model="Qwen/Qwen3-Reranker-0.6B",
)
```

## 配置建议

### 开发环境

```python
config = {
    "embedding_model": "Qwen/Qwen3-Embedding-0.6B",  # 轻量级
    "reranker_model": "Qwen/Qwen3-Reranker-0.6B",
    "device": "cpu",
    "enable_rerank": False,  # 加快开发速度
}
```

### 生产环境（GPU）

```python
config = {
    "embedding_model": "Qwen/Qwen3-Embedding-8B",   # 官方推荐
    "reranker_model": "Qwen/Qwen3-Reranker-8B",
    "device": "cuda",
    "enable_rerank": True,
}
```

### 高精度场景

```python
config = {
    "embedding_model": "Qwen/Qwen3-Embedding-8B",
    "reranker_model": "Qwen/Qwen3-Reranker-8B",
    "device": "cuda",
    "enable_rerank": True,
    # 调整检索参数
    "retrieve_top_k": 20,  # 检索更多候选
    "final_top_k": 5,      # 最终返回数量
}
```

## 模型特性

### Qwen3-Embedding

- **架构**: 基于Qwen3基础模型的专用embedding模型
- **训练**: 使用对比学习优化，适合检索任务
- **向量维度**: 根据具体模型配置
- **最大序列长度**: 512 tokens
- **优势**: 中英文双语优化，语义理解能力强

### Qwen3-Reranker

- **架构**: 基于Qwen3的序列分类模型
- **功能**: 计算query-document的相关性分数
- **输出**: 相关性概率分数（0-1之间）
- **优势**: 精准的重排序能力

## 性能对比

| 配置 | 精度 | 速度 | 内存占用 |
|------|------|------|----------|
| Qwen3-0.6B (embedding only) | ★★★☆☆ | ★★★★★ | ★★☆☆☆ |
| Qwen3-8B (embedding only) | ★★★★☆ | ★★★☆☆ | ★★★☆☆ |
| Qwen3-8B + Reranker-8B | ★★★★★ | ★★☆☆☆ | ★★★★★ |

## 与其他模型对比

### vs Qwen2.5

| 特性 | Qwen2.5 | Qwen3 |
|------|---------|-------|
| 发布时间 | 2024 | 2025 |
| Embedding专用模型 | ❌ | ✅ |
| Reranker专用模型 | ❌ | ✅ |
| 检索性能 | ★★★☆☆ | ★★★★★ |
| 中文支持 | ★★★★☆ | ★★★★★ |

### vs 其他Embedding模型

| 模型 | 维度 | 中文支持 | 检索性能 |
|------|------|----------|----------|
| text-embedding-3-small | 1536 | ★★☆☆☆ | ★★★☆☆ |
| bge-large-zh-v1.5 | 1024 | ★★★★☆ | ★★★★☆ |
| Qwen3-Embedding-8B | - | ★★★★★ | ★★★★★ |

## 高级用法

### 自定义模型路径

```python
# 使用本地模型
rag = Qwen3HybridRAGMemory(
    embedding_model="/path/to/local/Qwen3-Embedding-8B",
    reranker_model="/path/to/local/Qwen3-Reranker-8B",
)
```

### 混合使用

```python
# 使用不同大小的模型
rag = Qwen3HybridRAGMemory(
    embedding_model="Qwen/Qwen3-Embedding-8B",   # 大模型做embedding
    reranker_model="Qwen/Qwen3-Reranker-0.6B",  # 小模型做rerank
)
```

### 批量处理

```python
# 批量添加会话笔记
notes = [
    "用户喜欢日本料理",
    "用户计划下个月去欧洲",
]

for note in notes:
    rag.add_session_note(note)
```

## 常见问题

### Q: 如何选择模型大小？

**A:**
- **0.6B**: 适合开发测试、资源受限环境
- **8B**: 生产环境推荐，性能和速度的最佳平衡

### Q: 必须使用reranker吗？

**A:** 不是必须的。Reranker会显著提升精度但增加延迟：
- 快速响应：关闭reranker
- 高精度需求：启用reranker

### Q: CPU可以使用吗？

**A:** 可以，但速度较慢。建议：
- CPU环境：使用0.6B模型
- GPU环境：使用8B模型

### Q: 如何缓存模型？

**A:** 模型首次使用后会自动缓存到 `~/.cache/huggingface/`，或手动下载到本地指定路径。

### Q: 内存不足怎么办？

**A:** 几个方案：
1. 使用更小的模型（0.6B）
2. 关闭reranker
3. 减少max_length参数
4. 使用量化模型

## 参考资料

- [Qwen3-Embedding 官方文档](https://huggingface.co/Qwen/Qwen3-Embedding-8B)
- [Qwen3-Reranker 官方文档](https://huggingface.co/Qwen/Qwen3-Reranker-8B)
- [Qwen团队博客](https://qwenlm.github.io/blog/qwen3-embedding/)
- [技术论文](https://arxiv.org/abs/2601.04720)

## 示例代码

完整示例请参考：
- [tests/test_qwen_rag.py](../tests/test_qwen_rag.py) - 测试脚本
- [src/travel_agent/memory/qwen_rag.py](../src/travel_agent/memory/qwen_rag.py) - 实现代码
