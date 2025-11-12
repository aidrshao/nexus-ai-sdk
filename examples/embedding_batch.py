"""
Large-scale batch processing example for Nexus AI SDK
"""

import os
import time
from nexusai import NexusAIClient

def generate_sample_texts(count: int) -> list:
    """Generate sample texts for batch processing."""
    categories = [
        "科技", "教育", "医疗", "金融", "娱乐",
        "体育", "旅游", "美食", "艺术", "环保"
    ]

    templates = [
        "关于{category}的最新发展趋势分析",
        "{category}领域的创新技术应用",
        "如何在{category}行业中实现数字化转型",
        "{category}市场的未来发展机遇",
        "专家解读{category}产业的挑战与机遇"
    ]

    texts = []
    for i in range(count):
        category = categories[i % len(categories)]
        template = templates[i % len(templates)]
        text = template.format(category=category) + f" - 第{i+1}期"
        texts.append(text)

    return texts

def main():
    """Demonstrate large-scale batch processing."""

    # Initialize client
    client = NexusAIClient(
        api_key=os.getenv("NEXUS_API_KEY"),
        base_url="https://nexus-ai.juncai-ai.com/api/v1"
    )

    print("⚡ Large-Scale Batch Processing Example")
    print("=" * 50)

    # Different batch sizes to test
    test_cases = [
        {"count": 10, "batch_size": 5, "description": "Small batch"},
        {"count": 50, "batch_size": 10, "description": "Medium batch"},
        {"count": 100, "batch_size": 20, "description": "Large batch"},
    ]

    for case in test_cases:
        print(f"\n🧪 Testing {case['description']}: {case['count']} texts")
        print("-" * 40)

        # Generate sample texts
        texts = generate_sample_texts(case['count'])
        print(f"📝 Generated {len(texts)} sample texts")

        try:
            # Method 1: Standard batch embedding
            print(f"\n📊 Method 1: Standard batch (create)")
            start_time = time.time()
            response1 = client.embeddings.create(
                input=texts,
                model="BAAI/bge-base-zh-v1.5"
            )
            time1 = time.time() - start_time
            print(f"   ✅ Processed {len(response1.data)} embeddings")
            print(f"   ⏱️  Time: {time1:.2f}s")
            print(f"   🎯 Rate: {len(texts) / time1:.1f} texts/second")
            print(f"   🔢 Tokens: {response1.usage.total_tokens}")

            # Method 2: Optimized batch processing
            print(f"\n⚡ Method 2: Optimized batch (create_batch)")
            start_time = time.time()
            response2 = client.embeddings.create_batch(
                texts=texts,
                model="BAAI/bge-base-zh-v1.5",
                batch_size=case['batch_size']
            )
            time2 = time.time() - start_time
            print(f"   ✅ Processed {response2.batch_info.total_texts} embeddings")
            print(f"   📦 Batch size: {response2.batch_info.batch_size}")
            print(f"   🔄 Batches: {response2.batch_info.batches_processed}")
            print(f"   ⏱️  Time: {time2:.2f}s")
            print(f"   🎯 Rate: {len(texts) / time2:.1f} texts/second")
            print(f"   🔢 Tokens: {response2.usage.total_tokens}")

            # Performance comparison
            print(f"\n📈 Performance Comparison:")
            if time2 < time1:
                improvement = ((time1 - time2) / time1) * 100
                print(f"   🚀 Optimized batch is {improvement:.1f}% faster")
            else:
                slowdown = ((time2 - time1) / time1) * 100
                print(f"   ⚠️  Optimized batch is {slowdown:.1f}% slower")

            # Verify results are consistent
            if len(response1.data) == len(response2.data):
                print(f"   ✅ Both methods produced {len(response1.data)} embeddings")
            else:
                print(f"   ❌ Mismatch: {len(response1.data)} vs {len(response2.data)}")

        except Exception as e:
            print(f"   ❌ Error: {e}")

    # Stress test with very large batch
    print(f"\n🔥 Stress Test: Very Large Batch")
    print("-" * 40)

    try:
        large_texts = generate_sample_texts(500)
        print(f"📝 Generated {len(large_texts)} texts for stress test")

        start_time = time.time()
        response = client.embeddings.create_batch(
            texts=large_texts,
            model="BAAI/bge-base-zh-v1.5",
            batch_size=50  # Larger batch size for efficiency
        )
        total_time = time.time() - start_time

        print(f"✅ Successfully processed {response.batch_info.total_texts} texts")
        print(f"📦 Used {response.batch_info.batches_processed} batches of size {response.batch_info.batch_size}")
        print(f"⏱️  Total time: {total_time:.2f}s")
        print(f"🎯 Processing rate: {len(large_texts) / total_time:.1f} texts/second")
        print(f"🔢 Total tokens: {response.usage.total_tokens}")
        print(f"📊 Average time per text: {(total_time / len(large_texts)) * 1000:.1f}ms")

    except Exception as e:
        print(f"❌ Stress test failed: {e}")

    # Best practices summary
    print(f"\n💡 Best Practices Summary:")
    print("-" * 30)
    print("1. Use create_batch() for >10 texts")
    print("2. Optimal batch size: 20-50 texts")
    print("3. For >100 texts, use batch_size=50")
    print("4. Monitor token usage for cost control")
    print("5. Handle rate limits gracefully")

    print("\n" + "=" * 50)
    print("🏁 Batch processing examples completed!")

if __name__ == "__main__":
    main()