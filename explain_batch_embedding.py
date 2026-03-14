# -*- coding: utf-8 -*-
"""
批量 Embedding 解释示例
"""
import numpy as np

# 假设有3个文本
texts = [
    "日本京都旅游",
    "东京美食指南",
    "北海道滑雪攻略"
]

print("=" * 60)
print("批量 Embedding 示例")
print("=" * 60)

print(f"\n输入: {len(texts)} 个文本")
for i, text in enumerate(texts, 1):
    print(f"  {i}. {text}")

# 模拟批量生成 embedding 的结果
# 实际使用 DashScope API 会返回类似结构
batch_result = {
    "status_code": 200,
    "output": {
        "embeddings": [
            {
                "text_index": 0,
                "embedding": np.random.rand(1024).tolist()  # 文本1的向量
            },
            {
                "text_index": 1,
                "embedding": np.random.rand(1024).tolist()  # 文本2的向量
            },
            {
                "text_index": 2,
                "embedding": np.random.rand(1024).tolist()  # 文本3的向量
            }
        ]
    }
}

print(f"\n输出: {len(batch_result['output']['embeddings'])} 个向量")
for i, item in enumerate(batch_result['output']['embeddings'], 1):
    vector = item['embedding']
    print(f"  向量{i}: {len(vector)} 维")
    print(f"         前5个值: {vector[:5]}")

print("\n" + "=" * 60)
print("关键点:")
print("  [OK] 每个文本 -> 独立的向量")
print("  [OK] 一次API调用处理多个文本")
print("  [OK] 返回多个向量（不是合并成一个）")
print("=" * 60)

# 实际使用示例
print("\n实际代码对比:")
print("-" * 60)

print("\n[X] 方式1: 单个生成（慢）")
print("""
for text in texts:
    response = TextEmbedding.call(
        model="text-embedding-v3",
        input=text,  # 每次只传一个文本
    )
    # 需要调用3次API
""")

print("\n[OK] 方式2: 批量生成（快）")
print("""
response = TextEmbedding.call(
    model="text-embedding-v3",
    input=texts,  # 一次传3个文本
)
# 只需调用1次API

# 提取所有向量
embeddings = []
for item in response.output['embeddings']:
    embeddings.append(item['embedding'])
# 得到3个独立的向量
""")
