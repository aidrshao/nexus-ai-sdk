"""
Test SDK with OpenAI provider
"""
import time
from nexusai import NexusAIClient

try:
    from dotenv import load_dotenv
    load_dotenv()
except:
    pass


def test_sdk_with_openai():
    """Test SDK streaming with OpenAI instead of DeepSeek"""
    print("=" * 80)
    print("Test: SDK with OpenAI Provider")
    print("=" * 80)

    client = NexusAIClient()
    messages = [{"role": "user", "content": "Hi, write a short paragraph"}]

    print(f"\n[{time.time():.3f}] Starting SDK stream with OpenAI...")

    start_time = time.time()
    chunk_count = 0
    first_chunk_time = None

    try:
        for chunk in client.text.stream(
            messages=messages,
            provider="openai",
            model="gpt-4o-mini",
            max_tokens=100
        ):
            chunk_count += 1
            current_time = time.time()

            if chunk_count == 1:
                first_chunk_time = current_time
                delay = current_time - start_time
                print(f"\n[{current_time:.3f}] >> First chunk arrived")
                print(f"               Delay: {delay:.3f}s")

            if chunk_count % 10 == 0:
                print(f"[{current_time:.3f}] Chunk #{chunk_count}")

        total_time = time.time() - start_time
        first_chunk_delay = first_chunk_time - start_time if first_chunk_time else 999.0

        print(f"\nResults:")
        print(f"  Total chunks:      {chunk_count}")
        print(f"  Total time:        {total_time:.3f}s")
        print(f"  First chunk delay: {first_chunk_delay:.3f}s")

        print("\n" + "=" * 80)
        if first_chunk_delay < 3.0:
            print("Result: Backend API works well with OpenAI")
            print("  >> This suggests DeepSeek/DMXAPI is the issue")
        else:
            print("Result: Backend API is slow even with OpenAI")
            print("  >> This suggests backend has general issues")
        print("=" * 80)

    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_sdk_with_openai()
