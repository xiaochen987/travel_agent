# -*- coding: utf-8 -*-
"""
BM25 vs Dense Retrieval 解释
"""

print("=" * 70)
print("BM25 vs Dense Retrieval - 两种文档检索方法")
print("=" * 70)

# ========================================
# BM25 (稀疏检索 - Sparse Retrieval)
# ========================================
print("\n" + "=" * 70)
print("1. BM25 - 传统关键词匹配")
print("=" * 70)

print("\n核心思想:")
print("  基于关键词出现频率和文档长度进行匹配")

print("\n工作原理:")
print("  ┌────────────────────────────────────────┐")
print("  │ 查询: '京都 旅游 攻略'                  │")
print("  └────────────────────────────────────────┘")
print("                │")
print("                ▼")
print("  ┌────────────────────────────────────────┐")
print("  │ 分词: ['京都', '旅游', '攻略']          │")
print("  └────────────────────────────────────────┘")
print("                │")
print("                ▼")
print("  ┌────────────────────────────────────────┐")
print("  │ 文档1: '京都是一个旅游城市...'          │")
print("  │   - 包含 '京都' [OK]                   │")
print("  │   - 包含 '旅游' [OK]                   │")
print("  │   - 不包含 '攻略' [X]                  │")
print("  │   BM25分数: 2.5                        │")
print("  └────────────────────────────────────────┘")

print("\nBM25 计算公式:")
print("  score(D,Q) = Σ IDF(qi) × (f(qi,D) × (k1+1)) / (f(qi,D) + k1×(1-b+b×|D|/avgdl))")
print("")
print("  其中:")
print("    - f(qi,D): 词 qi 在文档 D 中的频率")
print("    - |D|: 文档长度")
print("    - avgdl: 平均文档长度")
print("    - k1, b: 调节参数")
print("    - IDF: 逆文档频率（词越罕见越重要）")

print("\n优点:")
print("  [OK] 可解释性强（能看到哪些词匹配）")
print("  [OK] 对精确匹配效果好（如专有名词）")
print("  [OK] 计算速度快")
print("  [OK] 不需要训练模型")

print("\n缺点:")
print("  [X] 无法理解语义（'汽车' 和 '车辆' 是不同的词）")
print("  [X] 依赖分词质量")
print("  [X] 词表匹配问题（同义词、近义词无法匹配）")

# ========================================
# Dense Retrieval (稠密检索)
# ========================================
print("\n" + "=" * 70)
print("2. Dense Retrieval - 语义向量检索")
print("=" * 70)

print("\n核心思想:")
print("  将文本转换为向量，通过向量相似度匹配语义")

print("\n工作原理:")
print("  ┌────────────────────────────────────────┐")
print("  │ 查询: '京都有什么好玩的景点？'          │")
print("  └────────────────────────────────────────┘")
print("                │")
print("                ▼")
print("  ┌────────────────────────────────────────┐")
print("  │ Embedding模型: Qwen3/BERT等            │")
print("  │ 查询向量: [0.1, -0.5, 0.8, ...] (1024维)│")
print("  └────────────────────────────────────────┘")
print("                │")
print("                ▼")
print("  ┌────────────────────────────────────────┐")
print("  │ 文档向量库:                             │")
print("  │   文档1: [0.2, -0.4, 0.7, ...]         │")
print("  │   文档2: [0.9, 0.1, -0.3, ...]         │")
print("  │   文档3: [0.15, -0.45, 0.75, ...]      │")
print("  └────────────────────────────────────────┘")
print("                │")
print("                ▼")
print("  ┌────────────────────────────────────────┐")
print("  │ 计算余弦相似度:                         │")
print("  │   文档1: 0.92 ← 最相关                 │")
print("  │   文档3: 0.87                          │")
print("  │   文档2: 0.15 ← 不相关                 │")
print("  └────────────────────────────────────────┘")

print("\n向量相似度计算:")
print("  similarity = cos(A, B) = (A · B) / (||A|| × ||B||")
print("")
print("  示例:")
print("    查询: '日本京都旅游'")
print("      向量: [0.1, -0.5, 0.8, 0.2]")
print("")
print("    文档: '京都是日本古都'")
print("      向量: [0.12, -0.48, 0.79, 0.22]")
print("")
print("    相似度 = 0.98 (非常相关！)")

print("\n优点:")
print("  [OK] 理解语义（'汽车' ≈ '车辆'）")
print("  [OK] 跨语言检索能力")
print("  [OK] 处理同义词、近义词")
print("  [OK] 更符合人类理解")

print("\n缺点:")
print("  [X] 可解释性差（是个黑盒）")
print("  [X] 需要大量算力（生成向量）")
print("  [X] 可能错过精确匹配")
print("  [X] 需要训练好的模型")

# ========================================
# 对比示例
# ========================================
print("\n" + "=" * 70)
print("3. 实际检索对比")
print("=" * 70)

print("\n场景: 用户搜索 '如何申请日本签证'")

print("\n【BM25 检索结果】")
print("  1. '日本签证申请流程指南' (score: 8.5)")
print("     - 完全匹配关键词 [OK]")
print("")
print("  2. '申请日本旅游签证的步骤' (score: 7.2)")
print("     - 包含大部分关键词 [OK]")
print("")
print("  3. '日本签证材料清单' (score: 6.8)")
print("     - 关键词匹配")
print("")
print("  50. '去日本旅游需要办理什么手续' (score: 1.2)")
print("     - 没有精确匹配 '签证' [X]")

print("\n【Dense 检索结果】")
print("  1. '去日本旅游需要办理什么手续' (score: 0.95)")
print("     - 语义高度相关（手续 ≈ 签证申请） [OK]")
print("")
print("  2. '日本签证申请流程指南' (score: 0.89)")
print("     - 直接相关")
print("")
print("  3. '日本入境注意事项' (score: 0.82)")
print("     - 语义相关（入境和签证相关）")
print("")
print("  15. '日本签证材料清单' (score: 0.65)")
print("     - 相关但不是最佳答案")

print("\n" + "=" * 70)
print("4. 最佳实践: 混合检索 (Hybrid Retrieval)")
print("=" * 70)

print("\n两阶段检索:")
print("  ┌──────────────┐      ┌──────────────┐")
print("  │   BM25       │      │   Dense      │")
print("  │  (召回100)   │      │  (召回100)   │")
print("  └──────────────┘      └──────────────┘")
print("         │                       │")
print("         └───────────┬───────────┘")
print("                     ▼")
print("           ┌──────────────┐")
print("           │  融合排序     │")
print("           │  (Reciprocal │")
print("           │   Rank Fusion)│")
print("           └──────────────┘")
print("                     │")
print("                     ▼")
print("           ┌──────────────┐")
print("           │  Reranker    │")
print("           │  (最终精排)   │")
print("           └──────────────┘")

print("\n混合检索优势:")
print("  [OK] BM25 保证精确匹配")
print("  [OK] Dense 保证语义理解")
print("  [OK] Reranker 进一步优化排序")
print("  [OK] 兼顾召回率和准确率")

# ========================================
# 代码示例
# ========================================
print("\n" + "=" * 70)
print("5. 代码示例")
print("=" * 70)

print("\n【BM25 检索】")
print("""
from rank_bm25 import BM25Okapi

# 1. 分词
tokenized_corpus = [
    ['京都', '是', '日本', '古都'],
    ['东京', '塔', '是', '地标'],
    ['金阁寺', '在', '京都']
]

# 2. 初始化 BM25
bm25 = BM25Okapi(tokenized_corpus)

# 3. 查询
query = '京都 旅游'.split()
scores = bm25.get_scores(query)

# 结果: [2.5, 0.3, 1.8]
""")

print("\n【Dense 检索】")
print("""
from dashscope import TextEmbedding

# 1. 生成查询向量
response = TextEmbedding.call(
    model='text-embedding-v3',
    input='京都旅游'
)
query_vector = response.output['embeddings'][0]['embedding']

# 2. 在向量数据库中搜索（使用 Milvus）
results = milvus_client.search(
    data=[query_vector],
    top_k=10
)

# 3. 返回最相关的文档
""")

print("\n【混合检索】")
print("""
# 1. BM25 召回
bm25_results = bm25_search(query, top_k=100)

# 2. Dense 召回
dense_results = dense_search(query, top_k=100)

# 3. 融合排序 (RRF)
def reciprocal_rank_fusion(results1, results2, k=60):
    scores = {}
    for rank, doc in enumerate(results1):
        doc_id = doc['id']
        scores[doc_id] = scores.get(doc_id, 0) + 1/(k + rank + 1)
    for rank, doc in enumerate(results2):
        doc_id = doc['id']
        scores[doc_id] = scores.get(doc_id, 0) + 1/(k + rank + 1)
    return sorted(scores.items(), key=lambda x: x[1], reverse=True)

fusion_results = reciprocal_rank_fusion(bm25_results, dense_results)

# 4. Rerank 精排
final_results = rerank(query, fusion_results[:20], top_k=5)
""")

print("\n" + "=" * 70)
print("总结")
print("=" * 70)
print("""
┌──────────┬──────────────┬────────────────┐
│  特性    │    BM25      │    Dense       │
├──────────┼──────────────┼────────────────┤
│ 匹配方式 │ 关键词匹配   │ 语义向量匹配   │
│ 可解释性 │ 强           │ 弱             │
│ 精确匹配 │ 优秀         │ 一般           │
│ 语义理解 │ 无           │ 优秀           │
│ 计算速度 │ 快           │ 慢（需GPU/API) │
│ 训练需求 │ 无           │ 需要预训练     │
│ 最佳场景 │ 专有名词检索 │ 自然语言查询   │
└──────────┴──────────────┴────────────────┘

推荐策略:
  - 简单项目: BM25 (快速、有效)
  - 复杂项目: 混合检索 (兼顾两者优势)
  - 高精度: 混合 + Reranker (三阶段检索)
""")
print("=" * 70)
