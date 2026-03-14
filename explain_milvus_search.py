# -*- coding: utf-8 -*-
"""
Milvus search 方法详解
"""

print("=" * 70)
print("Milvus search() 方法使用的检索技术")
print("=" * 70)

print("\n1. 核心检索方法: ANN (Approximate Nearest Neighbor)")
print("-" * 70)

print("\nMilvus 的 search() 方法使用的是:")
print("  方法名称: HNSW (Hierarchical Navigable Small World)")
print("  中文名称: 分层导航小世界图")

print("\n2. HNSW 工作原理")
print("-" * 70)

print("""
┌─────────────────────────────────────────────────────────┐
│              HNSW 图结构示意图                          │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  第0层 (最密集): ●──●──●──●──●──●──●──●               │
│                    │  │  │  │                          │
│  第1层:           ●──●──●──●                           │
│                       │                                 │
│  第2层:              ●                                 │
│                                                         │
│  ● = 向量节点                                           │
│  ─ = 连接边                                            │
└─────────────────────────────────────────────────────────┘

查询过程:
  1. 从顶层 (第2层) 开始
  2. 快速定位到目标区域
  3. 逐层向下细化搜索
  4. 在最底层 (第0层) 找到最近的邻居
""")

print("\n3. 相似度计算方法")
print("-" * 70)

print("\nMilvus 支持多种相似度度量:")

print("""
【L2 距离 (欧氏距离)】
  公式: d(A, B) = √(Σ(ai - bi)²)
  适用: 通用向量检索
  值越小越相似

【内积 (IP)】
  公式: IP(A, B) = Σ(ai × bi)
  适用: 归一化向量
  值越大越相似

【余弦相似度 (COSINE)】
  公式: cos(θ) = (A·B) / (||A|| × ||B||)
  适用: 文本向量检索 (推荐)
  值越大越相似 (范围: -1 到 1)
""")

print("\n4. 实际检索流程")
print("-" * 70)

print("""
用户查询: "日本京都旅游"
           │
           ▼
    ┌──────────────┐
    │  Qwen3       │
    │  Embedding   │  → [0.1, -0.5, 0.8, ...] (1024维)
    └──────────────┘
           │
           ▼
    ┌──────────────┐
    │  Milvus      │
    │  search()    │
    └──────────────┘
           │
           ├─── 【1. 粗筛】
           │     使用 HNSW 快速定位候选区域
           │     候选集: 1000+ 个向量
           │
           ├─── 【2. 精排】
           │     计算精确的余弦相似度
           │     候选集: top_k (例如20个)
           │
           └─── 【3. 返回结果】
                 返回 top_k 个最相关的向量及其元数据
""")

print("\n5. 代码示例")
print("-" * 70)

print("""
from pymilvus import MilvusClient

# 初始化客户端
client = MilvusClient(
    collection_name="travel_kb",
    uri="milvus_demo.db"  # 本地文件模式
)

# search() 方法详解
results = client.search(
    # 1. 查询向量
    data=[query_embedding],  # 查询向量列表

    # 2. 检索配置
    top_k=20,                # 返回前20个结果
    metric_type="COSINE",    # 使用余弦相似度

    # 3. 过滤条件 (可选)
    filter="source == 'destinations'",  # 只检索特定来源

    # 4. 输出字段 (可选)
    output_fields=["content", "title", "source"],
)

# 返回结果结构:
# [
#   [
#     {
#       'id': 'destinations_001',
#       'distance': 0.95,  # 相似度分数
#       'entity': {
#         'content': '京都是日本古都...',
#         'title': '京都旅游',
#         'source': 'destinations'
#       }
#     },
#     ...
#   ]
# ]
""")

print("\n6. HNSW vs 其他检索方法对比")
print("-" * 70)

print("""
┌─────────────┬──────────┬──────────┬────────────┐
│   方法      │  速度    │  准确率  │  内存占用   │
├─────────────┼──────────┼──────────┼────────────┤
│ FLAT (暴力) │ 慢 O(N)  │ 100%     │ 低         │
│ HNSW        │ 快 O(logN)│ 95-99%  │ 中等       │
│ IVF         │ 中等     │ 90-95%   │ 低         │
│ IVF+PQ      │ 很快     │ 85-90%   │ 很低       │
└─────────────┴──────────┴──────────┴────────────┘

推荐选择:
  - 小数据集 (< 10万): FLAT (精确搜索)
  - 中等数据集 (10万-100万): HNSW (平衡速度和准确率)
  - 大数据集 (> 100万): IVF+PQ (内存优先)
""")

print("\n7. 为什么选择 HNSW?")
print("-" * 70)

print("""
优势:
  ✓ 极快的查询速度 (O(log N) 复杂度)
  ✓ 高召回率 (95-99%)
  ✓ 支持动态增删数据
  ✓ 无需重新训练索引

劣势:
  ✗ 索引构建较慢
  ✗ 内存占用相对较高
  ✗ 索引文件较大

适合场景:
  ✅ 实时检索系统
  ✅ 频繁更新的数据集
  ✅ 需要高召回率的场景
""")

print("\n8. 检索性能优化")
print("-" * 70)

print("""
【索引参数调优】
  M: 每个节点的最大连接数 (默认: 16)
    - 越大: 搜索越快，内存越多
    - 推荐: 16-32

  efConstruction: 构建索引时的搜索宽度 (默认: 200)
    - 越大: 索引质量越高，构建越慢
    - 推荐: 200-500

【查询参数调优】
  ef: 查询时的搜索宽度 (默认: top_k)
    - 越大: 召回率越高，查询越慢
    - 推荐: top_k * 10

示例:
  # 创建索引
  client.create_index(
      collection_name="travel_kb",
      index_params={
          "index_type": "HNSW",
          "metric_type": "COSINE",
          "params": {
              "M": 16,              # 连接数
              "efConstruction": 200  # 构建宽度
          }
      }
  )

  # 查询
  results = client.search(
      data=[query_embedding],
      top_k=20,
      search_params={"ef": 200}  # 查询宽度
  )
""")

print("\n" + "=" * 70)
print("总结")
print("=" * 70)

print("""
Milvus 的 search() 方法使用:

1. 核心算法: HNSW (分层导航小世界图)
2. 相似度度量: 余弦相似度 (COSINE)
3. 检索策略: 两阶段 (粗筛 + 精排)
4. 查询复杂度: O(log N)
5. 召回率: 95-99%

这是一种 近似最近邻 (ANN) 检索方法，
在速度和准确率之间取得了很好的平衡！
""")
print("=" * 70)
