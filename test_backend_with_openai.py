"""
Test Nexus AI backend API with OpenAI (not DeepSeek)

This test addresses the backend team's suggestion:
"Test our API with OpenAI to isolate if our code has issues"
"""

import time
import httpx
import json
import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except:
    pass


def test_backend_with_openai():
    """
    Test Nexus AI backend API using OpenAI instead of DeepSeek.

    Purpose: If backend API works well with OpenAI but not DeepSeek,
             it suggests the issue is specific to DeepSeek/DMXAPI integration.
    """
    print("=" * 80)
    print("Test: Nexus AI Backend with OpenAI")
    print("=" * 80)

    api_key = os.getenv("NEXUS_API_KEY")
    base_url = os.getenv("NEXUS_BASE_URL", "https://nexus-ai.juncai-ai.com/api/v1")

    if not api_key:
        print("[ERROR] NEXUS_API_KEY not found")
        return None

    print(f"Endpoint: {base_url}/invoke")
    print("Provider: OpenAI")
    print("Model: gpt-4o-mini")
    print("Purpose: Test if backend API has issues with ALL providers or just DeepSeek")

    request_body = {
        "task_type": "text_generation",
        "input": {
            "messages": [{"role": "user", "content": "请写一篇100字的文章"}]
        },
        "provider": "openai",  # ← Using OpenAI instead of DeepSeek
        "model": "gpt-4o-mini",
        "stream": True,
        "config": {
            "temperature": 0.7,
            "max_tokens": 300
        }
    }

    start_time = time.time()
    chunk_count = 0
    first_chunk_time = None
    chunk_times = []

    try:
        print(f"\n[{time.time():.3f}] Starting request with OpenAI...")

        with httpx.Client(
            timeout=httpx.Timeout(connect=5.0, read=None, write=5.0, pool=5.0)
        ) as client:
            with client.stream(
                "POST",
                f"{base_url}/invoke",
                json=request_body,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                }
            ) as response:
                if response.status_code != 200:
                    print(f"[ERROR] HTTP {response.status_code}")
                    try:
                        error_data = response.json()
                        print(f"Error: {error_data}")
                    except:
                        print(f"Response: {response.text}")
                    return None

                print(f"[OK] HTTP connection established (status: {response.status_code})")

                # Parse SSE stream
                buffer = b""
                for raw_chunk in response.iter_bytes(chunk_size=64):
                    buffer += raw_chunk

                    while b"\n" in buffer:
                        line_bytes, buffer = buffer.split(b"\n", 1)
                        line = line_bytes.strip().decode('utf-8', errors='ignore')

                        if not line:
                            continue

                        if line.startswith("data: "):
                            data = line[6:]

                            if data == "[DONE]":
                                break

                            try:
                                json_data = json.loads(data)
                                # Check for content in delta
                                if "delta" in json_data:
                                    delta = json_data["delta"]
                                    if "content" in delta and delta["content"]:
                                        chunk_count += 1
                                        current_time = time.time()
                                        elapsed = current_time - start_time
                                        chunk_times.append(elapsed)

                                        if chunk_count == 1:
                                            first_chunk_time = current_time
                                            delay = current_time - start_time
                                            print(f"\n[{current_time:.3f}] >> FIRST CHUNK from OpenAI")
                                            print(f"               Delay: {delay:.3f}s")

                                            if delay < 1.0:
                                                print(f"               Status: EXCELLENT")
                                            elif delay < 3.0:
                                                print(f"               Status: GOOD")
                                            else:
                                                print(f"               Status: SLOW")

                                        if chunk_count % 20 == 0:
                                            print(f"[{current_time:.3f}] Chunk #{chunk_count}")

                            except json.JSONDecodeError:
                                pass

        total_time = time.time() - start_time
        first_chunk_delay = first_chunk_time - start_time if first_chunk_time else 999.0

        print(f"\nResults:")
        print(f"  Total chunks:      {chunk_count}")
        print(f"  Total time:        {total_time:.3f}s")
        print(f"  First chunk delay: {first_chunk_delay:.3f}s")
        if chunk_count > 0:
            print(f"  Avg speed:         {chunk_count/total_time:.1f} chunks/s")

        # Analyze distribution
        if len(chunk_times) >= 20:
            first_10_span = chunk_times[9] - chunk_times[0]
            second_10_span = chunk_times[19] - chunk_times[10]

            print(f"\nTime distribution:")
            print(f"  First 10 chunks:   {first_10_span:.3f}s")
            print(f"  Second 10 chunks:  {second_10_span:.3f}s")

            if first_10_span < 0.05:
                print(f"  Pattern: BATCH ARRIVAL")
            elif abs(first_10_span - second_10_span) < 0.5:
                print(f"  Pattern: EVEN DISTRIBUTION")
            else:
                print(f"  Pattern: UNEVEN")

        # Conclusion
        print("\n" + "=" * 80)
        print("Conclusion:")
        print("=" * 80)

        if first_chunk_delay < 3.0:
            print("\n✅ Backend API works well with OpenAI")
            print("   >> First chunk < 3s")
            print("   >> Backend code implementation is correct")
            print("\nThis suggests:")
            print("   - The issue is specific to DeepSeek/DMXAPI")
            print("   - Backend team's code is fine")
            print("   - Problem is either:")
            print("     a) DMXAPI's DeepSeek streaming performance")
            print("     b) DeepSeek's CoT (Chain of Thought) behavior")

        else:
            print("\n❌ Backend API is slow even with OpenAI")
            print(f"   >> First chunk delay: {first_chunk_delay:.1f}s")
            print("\nThis suggests:")
            print("   - Backend API has configuration/implementation issues")
            print("   - Not specific to DeepSeek")
            print("   - Should check:")
            print("     - Uvicorn configuration (httptools)")
            print("     - Middleware overhead")
            print("     - Network/Docker configuration")

        print("=" * 80)

        return {
            "chunk_count": chunk_count,
            "total_time": total_time,
            "first_chunk_delay": first_chunk_delay,
            "chunk_times": chunk_times
        }

    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("DIAGNOSTIC TEST: Backend API with OpenAI")
    print("=" * 80)
    print("\nPurpose: Isolate if backend API has general issues or DeepSeek-specific issues")
    print("Suggested by: Backend team")
    print("\nTest logic:")
    print("  - If OpenAI is fast → Backend code is fine, issue is DeepSeek/DMXAPI")
    print("  - If OpenAI is slow → Backend has general streaming issues")
    print("\n" + "=" * 80 + "\n")

    result = test_backend_with_openai()

    if result:
        print("\n" + "=" * 80)
        print("Diagnostic Summary")
        print("=" * 80)

        delay = result['first_chunk_delay']

        if delay < 3.0:
            print("\n✅ Backend API is healthy")
            print("\nRoot cause analysis:")
            print("  - Backend code: ✅ CORRECT")
            print("  - Issue location: DMXAPI/DeepSeek")
            print("\nRecommended actions:")
            print("  1. Run test_dmxapi_direct.py to confirm DMXAPI performance")
            print("  2. Use OpenAI for streaming tasks (production workaround)")
            print("  3. Research DeepSeek CoT streaming behavior")
            print("  4. Contact DMXAPI team about streaming optimization")

        else:
            print("\n❌ Backend API has performance issues")
            print("\nRoot cause analysis:")
            print("  - Backend code: ⚠️  NEEDS INVESTIGATION")
            print("  - Issue: General streaming delay (not DeepSeek-specific)")
            print("\nRecommended actions:")
            print("  1. Add --http httptools to Uvicorn")
            print("  2. Profile backend API with py-spy or similar")
            print("  3. Check middleware overhead")
            print("  4. Review Docker network configuration")
            print("  5. Test in different environment (non-Docker)")
