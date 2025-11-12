"""Simple integration test for embedding functionality."""

import os
import sys
from nexusai import NexusAIClient

# Windows GBK encoding fix
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def test_embedding_integration():
    """Test basic embedding functionality with real API."""

    # Get API key from environment
    api_key = os.getenv("NEXUS_API_KEY")
    if not api_key:
        print("❌ NEXUS_API_KEY not found in environment")
        return False

    # Initialize client
    try:
        client = NexusAIClient(
            api_key=api_key,
            base_url="https://nexus-ai.juncai-ai.com/api/v1"
        )
        print("✅ Client initialized successfully")
    except Exception as e:
        print(f"❌ Client initialization failed: {e}")
        return False

    # Test embeddings property access
    try:
        embeddings = client.embeddings
        print("✅ Embeddings resource accessed successfully")
    except Exception as e:
        print(f"❌ Embeddings resource access failed: {e}")
        return False

    # Test health check
    try:
        health = embeddings.health_check()
        print(f"✅ Health check successful: {health.status}")
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

    # Test model list
    try:
        models = embeddings.list_models()
        print(f"✅ Model list retrieved: {len(models.data)} models available")
        for model in models.data:
            print(f"   - {model.id}: {model.dimensions} dimensions")
    except Exception as e:
        print(f"❌ Model list failed: {e}")
        return False

    # Test single text embedding
    try:
        response = embeddings.create(
            input="你好，这是一个测试文本",
            model="BAAI/bge-base-zh-v1.5"
        )
        print(f"✅ Single text embedding successful: {len(response.data[0].embedding)} dimensions")
    except Exception as e:
        print(f"❌ Single text embedding failed: {e}")
        return False

    # Test batch embedding
    try:
        response = embeddings.create(
            input=["文本1", "文本2", "文本3"],
            model="BAAI/bge-base-zh-v1.5"
        )
        print(f"✅ Batch embedding successful: {len(response.data)} embeddings")
    except Exception as e:
        print(f"❌ Batch embedding failed: {e}")
        return False

    # Test optimized batch
    try:
        response = embeddings.create_batch(
            texts=["测试文本1", "测试文本2"],
            model="BAAI/bge-base-zh-v1.5",
            batch_size=32
        )
        print(f"✅ Optimized batch embedding successful: {response.batch_info.total_texts} texts processed")
    except Exception as e:
        print(f"❌ Optimized batch embedding failed: {e}")
        return False

    print("\n🎉 All embedding tests passed!")
    return True

if __name__ == "__main__":
    test_embedding_integration()