# -*- coding: utf-8 -*-
"""
Download Qwen3 Models
"""
import os
import sys
from modelscope import snapshot_download

# Set UTF-8 encoding for Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Set cache directory
cache_dir = os.path.join(os.path.dirname(__file__), "..", "models")

# Download Qwen3 Embedding model
print("=" * 60)
print("Downloading Qwen3-Embedding-0.6B model...")
embedding_model_dir = snapshot_download(
    'Qwen/Qwen3-Embedding-0.6B',
    cache_dir=cache_dir,
    revision='master'
)

print(f"Model downloaded to: {embedding_model_dir}")
embedding_model_path = os.path.join(embedding_model_dir, 'model')

# Save embedding model path
with open(os.path.join(cache_dir, 'qwen_embedding_path.txt'), 'w', encoding='utf-8') as f:
    f.write(embedding_model_path)
print(f"Embedding model path saved to: {os.path.join(cache_dir, 'qwen_embedding_path.txt')}")

# Download Qwen3 Reranker model
print("\n" + "=" * 60)
print("Downloading Qwen3-Reranker-0.6B model...")
reranker_model_dir = snapshot_download(
    'Qwen/Qwen3-Reranker-0.6B',
    cache_dir=cache_dir,
    revision='master'
)

print(f"Model downloaded to: {reranker_model_dir}")
reranker_model_path = os.path.join(reranker_model_dir, 'model')

# Save reranker model path
with open(os.path.join(cache_dir, 'qwen_reranker_path.txt'), 'w', encoding='utf-8') as f:
    f.write(reranker_model_path)
print(f"Reranker model path saved to: {os.path.join(cache_dir, 'qwen_reranker_path.txt')}")

print("\n" + "=" * 60)
print("All models downloaded successfully!")
print(f"Embedding model: {embedding_model_path}")
print(f"Reranker model: {reranker_model_path}")
print("=" * 60)
