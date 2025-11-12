"""
Test DMXAPI directly (bypass Nexus AI backend)

This test addresses the backend team's concern:
"SDK team should test DMXAPI directly to isolate the root cause"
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


def test_dmxapi_direct():
    """
    Test DMXAPI streaming performance directly.

    This completely bypasses:
    - Nexus AI SDK
    - Nexus AI backend API
    - All middleware

    Purpose: Isolate DMXAPI's streaming performance
    """
    print("=" * 80)
    print("Test: DMXAPI Direct (Complete Bypass)")
    print("=" * 80)

    # DMXAPI credentials
    dmxapi_key = os.getenv("DMXAPI_KEY")
    dmxapi_base_url = os.getenv("DMXAPI_BASE_URL", "https://dmxapi.juncai-ai.com/v1")

    if not dmxapi_key:
        print("[ERROR] DMXAPI_KEY not found")
        print("Please set: export DMXAPI_KEY='your_dmxapi_key'")
        return None

    print(f"Endpoint: {dmxapi_base_url}/chat/completions")
    print("Model: deepseek-v3.2-exp")
    print("Method: Direct httpx to DMXAPI (bypass everything)")

    # OpenAI-compatible request format
    request_body = {
        "model": "deepseek-v3.2-exp",
        "messages": [
            {"role": "user", "content": "请写一篇100字的文章"}
        ],
        "stream": True,
        "temperature": 0.7,
        "max_tokens": 300
    }

    start_time = time.time()
    chunk_count = 0
    first_chunk_time = None
    chunk_times = []

    try:
        print(f"\n[{time.time():.3f}] Starting direct DMXAPI request...")

        with httpx.Client(
            timeout=httpx.Timeout(connect=10.0, read=None, write=10.0, pool=10.0),
            verify=False  # Disable SSL verification for testing
        ) as client:
            with client.stream(
                "POST",
                f"{dmxapi_base_url}/chat/completions",
                json=request_body,
                headers={
                    "Authorization": f"Bearer {dmxapi_key}",
                    "Content-Type": "application/json"
                }
            ) as response:
                if response.status_code != 200:
                    print(f"[ERROR] HTTP {response.status_code}: {response.text}")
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

                        # SSE format: "data: <json>"
                        if line.startswith("data: "):
                            data = line[6:]

                            # Check for stream end
                            if data == "[DONE]":
                                break

                            try:
                                json_data = json.loads(data)
                                # OpenAI format: choices[0].delta.content
                                if "choices" in json_data and len(json_data["choices"]) > 0:
                                    delta = json_data["choices"][0].get("delta", {})
                                    if "content" in delta:
                                        chunk_count += 1
                                        current_time = time.time()
                                        elapsed = current_time - start_time
                                        chunk_times.append(elapsed)

                                        if chunk_count == 1:
                                            first_chunk_time = current_time
                                            delay = current_time - start_time
                                            print(f"\n[{current_time:.3f}] >> FIRST CHUNK from DMXAPI")
                                            print(f"               Delay: {delay:.3f}s")

                                            if delay < 1.0:
                                                print(f"               Status: EXCELLENT (< 1s)")
                                            elif delay < 5.0:
                                                print(f"               Status: GOOD (< 5s)")
                                            elif delay < 10.0:
                                                print(f"               Status: ACCEPTABLE (< 10s)")
                                            else:
                                                print(f"               Status: TOO SLOW (> 10s)")

                                        if chunk_count % 20 == 0:
                                            print(f"[{current_time:.3f}] Chunk #{chunk_count}")

                            except json.JSONDecodeError:
                                pass  # Skip invalid JSON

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

            if first_10_span < 0.05 and second_10_span < 0.05:
                print(f"  Pattern: BATCH ARRIVAL (not true streaming)")
            elif abs(first_10_span - second_10_span) < 0.5:
                print(f"  Pattern: EVEN DISTRIBUTION (true streaming)")
            else:
                print(f"  Pattern: UNEVEN (may be DeepSeek CoT phases)")

        # Final conclusion
        print("\n" + "=" * 80)
        print("Conclusion:")
        print("=" * 80)

        if first_chunk_delay < 5.0:
            print("\n[OK] DMXAPI streaming works well")
            print("   >> First chunk < 5s")
            print("   >> This suggests the backend API may have additional delay")
            print("\nRecommendation:")
            print("   - Backend team should profile their API")
            print("   - Check Uvicorn configuration (httptools)")
            print("   - Check middleware and network settings")

        elif first_chunk_delay < 15.0:
            print("\n[WARNING] DMXAPI has moderate delay")
            print(f"   >> First chunk delay: {first_chunk_delay:.1f}s")
            print("   >> This may be DeepSeek CoT (Chain of Thought) behavior")
            print("\nRecommendation:")
            print("   - Verify if this is expected DeepSeek behavior")
            print("   - Consider using other models for streaming")
            print("   - Backend API may also contribute to total delay")

        else:
            print("\n[ERROR] DMXAPI has significant delay")
            print(f"   >> First chunk delay: {first_chunk_delay:.1f}s")
            print("   >> Backend team is correct: DMXAPI is the main bottleneck")
            print("\nRecommendation:")
            print("   - Switch to OpenAI/Claude for streaming tasks")
            print("   - Use DeepSeek for batch/non-streaming tasks")
            print("   - Contact DMXAPI team about streaming performance")

        print("=" * 80)

        return {
            "chunk_count": chunk_count,
            "total_time": total_time,
            "first_chunk_delay": first_chunk_delay,
            "chunk_times": chunk_times
        }

    except httpx.ConnectError as e:
        print(f"\n[ERROR] Connection failed: {e}")
        print("Possible causes:")
        print("  - DMXAPI service is down")
        print("  - Invalid DMXAPI_BASE_URL")
        print("  - Network firewall blocking")
        return None

    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("CRITICAL TEST: Isolate DMXAPI Performance")
    print("=" * 80)
    print("\nPurpose: Determine if DMXAPI is the root cause of streaming delay")
    print("Requested by: Backend team")
    print("\nThis test will:")
    print("  1. Bypass Nexus AI SDK completely")
    print("  2. Bypass Nexus AI backend API completely")
    print("  3. Test DMXAPI directly")
    print("\n" + "=" * 80 + "\n")

    result = test_dmxapi_direct()

    if result:
        print("\n" + "=" * 80)
        print("Next Steps Based on Results")
        print("=" * 80)

        delay = result['first_chunk_delay']

        if delay < 5.0:
            print("\n1. Backend team should investigate their API")
            print("2. Run test_backend_with_openai.py to confirm")
            print("3. Profile backend API for bottlenecks")

        elif delay < 15.0:
            print("\n1. Research DeepSeek CoT streaming behavior")
            print("2. Test with different DeepSeek models")
            print("3. Consider hybrid approach (DeepSeek + OpenAI)")

        else:
            print("\n1. Backend team is correct about DMXAPI")
            print("2. SDK team should acknowledge testing gap")
            print("3. Switch streaming tasks to OpenAI/Claude")
