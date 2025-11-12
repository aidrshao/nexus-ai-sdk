"""
Similarity calculation example using Nexus AI SDK embeddings
"""

import os
import numpy as np
from nexusai import NexusAIClient

def cosine_similarity(vec1, vec2):
    """Calculate cosine similarity between two vectors."""
    vec1 = np.array(vec1)
    vec2 = np.array(vec2)

    dot_product = np.dot(vec1, vec2)
    magnitude = np.linalg.norm(vec1) * np.linalg.norm(vec2)

    if magnitude == 0:
        return 0

    return dot_product / magnitude

def main():
    """Demonstrate similarity calculation with embeddings."""

    # Initialize client
    client = NexusAIClient(
        api_key=os.getenv("NEXUS_API_KEY"),
        base_url="https://nexus-ai.juncai-ai.com/api/v1"
    )

    print("🧮 Similarity Calculation with Embeddings")
    print("=" * 50)

    # Test texts with different similarity levels
    texts = {
        "query": "人工智能技术发展",
        "similar_1": "AI技术的进步",
        "similar_2": "机器学习算法改进",
        "different_1": "今天天气很好",
        "different_2": "我喜欢吃苹果"
    }

    try:
        # Generate embeddings for all texts
        print("🔄 Generating embeddings...")
        all_texts = list(texts.values())
        response = client.embeddings.create(
            input=all_texts,
            model="BAAI/bge-base-zh-v1.5"
        )

        # Extract vectors
        vectors = {
            key: response.data[i].embedding
            for i, key in enumerate(texts.keys())
        }

        print(f"✅ Generated {len(vectors)} embeddings ({len(vectors['query'])} dimensions each)")

        # Calculate similarities with query
        print(f"\n📊 Similarity to query: '{texts['query']}'")
        print("-" * 50)

        similarities = {}
        for key, text in texts.items():
            if key != "query":
                sim = cosine_similarity(vectors["query"], vectors[key])
                similarities[key] = sim
                print(f"{text:25} | {sim:.4f}")

        # Rank by similarity
        print(f"\n🏆 Ranking (most to least similar):")
        print("-" * 50)

        sorted_items = sorted(similarities.items(), key=lambda x: x[1], reverse=True)
        for i, (key, sim) in enumerate(sorted_items, 1):
            emoji = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else "🔸"
            print(f"{emoji} {texts[key]:25} | {sim:.4f}")

        # Similarity matrix for all pairs
        print(f"\n📈 Full Similarity Matrix:")
        print("-" * 60)

        keys = list(texts.keys())
        print(f"{'':15}", end="")
        for key in keys:
            print(f"{key:8}", end="")
        print()

        for i, key1 in enumerate(keys):
            print(f"{key1:15}", end="")
            for j, key2 in enumerate(keys):
                if i == j:
                    print(f"{'1.0000':8}", end="")
                else:
                    sim = cosine_similarity(vectors[key1], vectors[key2])
                    print(f"{sim:8.4f}", end="")
            print()

        # Analysis
        print(f"\n🔍 Analysis:")
        print("-" * 30)
        highest_sim = max(similarities.values())
        lowest_sim = min(similarities.values())

        print(f"Highest similarity: {highest_sim:.4f}")
        print(f"Lowest similarity:  {lowest_sim:.4f}")
        print(f"Similarity range:   {highest_sim - lowest_sim:.4f}")

        if highest_sim > 0.7:
            print("✅ Strong semantic similarity detected")
        elif highest_sim > 0.5:
            print("⚠️  Moderate semantic similarity")
        else:
            print("❌ Low semantic similarity")

    except Exception as e:
        print(f"❌ Error: {e}")

    print("\n" + "=" * 50)
    print("🎯 Similarity analysis completed!")

if __name__ == "__main__":
    main()