"""
Basic embedding usage examples for Nexus AI SDK v0.2.3
"""

import os
import sys
from nexusai import NexusAIClient

# Windows GBK encoding fix
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def main():
    """Basic embedding examples."""

    # Initialize client
    client = NexusAIClient(
        api_key=os.getenv("NEXUS_API_KEY"),
        base_url="https://nexus-ai.juncai-ai.com/api/v1"  # Production URL
    )

    print("🚀 Nexus AI SDK v0.2.3 - Embedding Examples")
    print("=" * 50)

    # Example 1: Single text embedding
    print("\n1️⃣ Single Text Embedding")
    try:
        response = client.embeddings.create(
            input="你好，这是一个测试文本",
            model="BAAI/bge-base-zh-v1.5"
        )
        print(f"✅ Generated {len(response.data[0].embedding)}-dimensional vector")
        print(f"   Token usage: {response.usage.total_tokens} tokens")
        print(f"   Model: {response.model}")
    except Exception as e:
        print(f"❌ Error: {e}")

    # Example 2: Batch embedding (multiple texts)
    print("\n2️⃣ Batch Text Embedding")
    try:
        texts = [
            "人工智能正在改变世界",
            "机器学习是AI的核心技术",
            "深度学习模型处理复杂数据",
            "自然语言处理理解人类语言",
            "计算机视觉识别图像内容"
        ]
        response = client.embeddings.create(
            input=texts,
            model="BAAI/bge-base-zh-v1.5"
        )
        print(f"✅ Generated embeddings for {len(response.data)} texts")
        print(f"   Each vector: {len(response.data[0].embedding)} dimensions")
        print(f"   Total tokens: {response.usage.total_tokens}")
    except Exception as e:
        print(f"❌ Error: {e}")

    # Example 3: Optimized batch processing
    print("\n3️⃣ Optimized Batch Processing")
    try:
        large_texts = [f"这是第{i}个测试文本，用于批量处理示例" for i in range(1, 21)]
        response = client.embeddings.create_batch(
            texts=large_texts,
            model="BAAI/bge-base-zh-v1.5",
            batch_size=10  # Process 10 texts per batch
        )
        print(f"✅ Processed {response.batch_info.total_texts} texts")
        print(f"   Batch size: {response.batch_info.batch_size}")
        print(f"   Batches processed: {response.batch_info.batches_processed}")
        if response.batch_info.processing_time:
            print(f"   Processing time: {response.batch_info.processing_time:.2f}s")
    except Exception as e:
        print(f"❌ Error: {e}")

    # Example 4: Model information
    print("\n4️⃣ Available Models")
    try:
        models = client.embeddings.list_models()
        print(f"✅ Found {len(models.data)} available models:")
        for model in models.data:
            print(f"   - {model.id}")
            print(f"     Dimensions: {model.dimensions}")
            print(f"     Description: {model.description}")
    except Exception as e:
        print(f"❌ Error: {e}")

    # Example 5: Health check
    print("\n5️⃣ Service Health Check")
    try:
        health = client.embeddings.health_check()
        print(f"✅ Service status: {health.status}")
        print(f"   Service: {health.service}")
        print(f"   Default dimensions: {health.model_dimension}")
    except Exception as e:
        print(f"❌ Error: {e}")

    print("\n" + "=" * 50)
    print("🎉 All examples completed!")

if __name__ == "__main__":
    main()