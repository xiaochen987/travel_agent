# 使用ModelScope的Qwen3-0.6B模型快速开始

## 概述

本指南介绍如何从阿里云ModelScope加载Qwen3-0.6B模型，实现一个轻量级但功能强大的RAG系统。

## 为什么选择ModelScope？

- ✅ 国内访问速度快
- ✅ 模型托管在阿里云
- ✅ 官方支持
- ✅ 0.6B模型轻量高效

## 安装

### 1. 安装依赖

```bash
# 安装ModelScope和相关依赖
pip install modelscope torch transformers numpy

# 或者使用requirements文件
pip install -r requirements/qwen3.txt
```

### 2. 验证安装

```bash
python -c "import modelscope; print('ModelScope安装成功')"
```

## 快速开始

### 基础使用

```python
from travel_agent.memory.qwen_rag import Qwen3HybridRAGMemory

# 初始化（使用ModelScope的0.6B模型）
rag = Qwen3HybridRAGMemory(
    embedding_model="Qwen/Qwen3-Embedding-0.6B",
    reranker_model="Qwen/Qwen3-Reranker-0.6B",
    use_modelscope=True,  # 从ModelScope加载
)

# 检索
results = rag.retrieve("日本旅游签证需要什么材料？", top_k=5)

for hit in results:
    print(f"[{hit.source}] Score: {hit.score:.3f}")
    print(f"Content: {hit.content}")
```

### 运行示例

```bash
python examples/qwen3_modelscope_example.py
```

## 模型配置

### 推荐配置（轻量级）

```python
config = {
    "embedding_model": "Qwen/Qwen3-Embedding-0.6B",
    "reranker_model": "Qwen/Qwen3-Reranker-0.6B",
    "use_modelscope": True,
    "enable_rerank": True,
    "device": "cpu",  # 或 "cuda"
}
```

### 高性能配置（需要GPU）

```python
config = {
    "embedding_model": "Qwen/Qwen3-Embedding-8B",
    "reranker_model": "Qwen/Qwen3-Reranker-8B",
    "use_modelscope": True,
    "enable_rerank": True,
    "device": "cuda",
}
```

### 仅使用Embedding（更快）

```python
config = {
    "embedding_model": "Qwen/Qwen3-Embedding-0.6B",
    "use_modelscope": True,
    "enable_rerank": False,  # 关闭reranker
}
```

## ModelScope模型列表

### Embedding模型

| 模型ID | 参数量 | 适用场景 |
|--------|--------|----------|
| `Qwen/Qwen3-Embedding-0.6B` | 0.6B | 轻量级、开发测试 |
| `Qwen/Qwen3-Embedding-8B` | 8B | 生产环境 |

### Reranker模型

| 模型ID | 参数量 | 适用场景 |
|--------|--------|----------|
| `Qwen/Qwen3-Reranker-0.6B` | 0.6B | 轻量级、开发测试 |
| `Qwen/Qwen3-Reranker-8B` | 8B | 生产环境 |

## 模型下载位置

ModelScope会自动将模型下载到：

**Windows:**
```
C:\Users\<用户名>\.cache\modelscope\hub\
```

**Linux/Mac:**
```
~/.cache/modelscope/hub/
```

## 常见问题

### Q: 首次运行很慢？

**A:** 首次运行需要下载模型（约1-2GB），之后会自动使用缓存。

### Q: 如何查看模型下载进度？

**A:** ModelScope会自动显示下载进度条。

### Q: 可以离线使用吗？

**A:** 可以。首次在线下载后，模型会缓存在本地，之后可以离线使用。

### Q: 如何切换到HuggingFace？

**A:** 设置 `use_modelscope=False`：

```python
rag = Qwen3HybridRAGMemory(
    embedding_model="Qwen/Qwen3-Embedding-0.6B-GGUF",
    use_modelscope=False,  # 使用HuggingFace
)
```

### Q: CPU模式可以运行吗？

**A:** 可以，0.6B模型在CPU上也能正常运行，只是速度较慢。

### Q: 内存不足怎么办？

**A:** 几个方案：
1. 使用0.6B模型（默认）
2. 关闭reranker（`enable_rerank=False`）
3. 减少max_length参数

## 性能参考

| 配置 | 检索时间 | 内存占用 |
|------|----------|----------|
| 0.6B CPU + Reranker | ~3-5秒 | ~2GB |
| 0.6B CPU + 无Reranker | ~1-2秒 | ~1.5GB |
| 0.6B GPU + Reranker | ~0.5-1秒 | ~2GB |
| 0.6B GPU + 无Reranker | ~0.3-0.5秒 | ~1.5GB |

## 与HuggingFace版本对比

| 特性 | ModelScope | HuggingFace |
|------|-----------|-------------|
| 国内速度 | ⚡⚡⚡⚡⚡ | ⚡⚡☆☆☆ |
| 0.6B模型 | ✅ | GGUF格式 |
| 8B模型 | ✅ | ✅ |
| 更新速度 | 快 | 快 |
| 社区支持 | 国内 | 国际 |

## 下一步

- 查看 [完整文档](qwen3_models_guide.md)
- 运行 [测试脚本](../tests/test_qwen_rag.py)
- 查看 [示例代码](../examples/qwen3_modelscope_example.py)

## 参考链接

- [ModelScope官网](https://www.modelscope.cn/)
- [Qwen3-Embedding (ModelScope)](https://www.modelscope.cn/models/Qwen/Qwen3-Embedding-0.6B)
- [Qwen3-Reranker (ModelScope)](https://www.modelscope.cn/models/Qwen/Qwen3-Reranker-0.6B)
- [Qwen团队博客](https://qwenlm.github.io/)
