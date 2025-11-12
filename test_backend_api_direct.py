"""
Direct backend API test - no emojis, GBK compatible
"""
import time
import httpx
import json
import os

# Try to load from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except:
    pass

def test_backend_api_direct():
    """Test backend API directly with httpx"""
    print("=" * 80)
    print("Test: Direct Backend API (httpx)")
    print("=" * 80)

    api_key = os.getenv("NEXUS_API_KEY")
    base_url = os.getenv("NEXUS_BASE_URL", "https://nexus-ai.juncai-ai.com/api/v1")

    if not api_key:
        print("[ERROR] NEXUS_API_KEY not found")
        return None

    print(f"Endpoint: {base_url}/invoke")
    print(f"Method: httpx with small chunks (64 bytes)")

    request_body = {
        "task_type": "text_generation",
        "input": {"messages": [{"role": "user", "content": "请写一篇100字的文章"}]},
        "model": "deepseek-v3.2-exp",
        "stream": True,
        "config": {"temperature": 0.7, "max_tokens": 300}
    }

    start_time = time.time()
    chunk_count = 0
    first_chunk_time = None
    chunk_times = []

    try:
        print(f"\n[{time.time():.3f}] Starting request...")

        with httpx.Client(timeout=httpx.Timeout(connect=5.0, read=None, write=5.0, pool=5.0)) as client:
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
                    print(f"[ERROR] HTTP {response.status_code}: {response.text}")
                    return None

                print(f"[OK] HTTP connection established (status: {response.status_code})")

                # Read with small chunks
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

                            chunk_count += 1
                            current_time = time.time()
                            elapsed = current_time - start_time
                            chunk_times.append(elapsed)

                            if chunk_count == 1:
                                first_chunk_time = current_time
                                delay = current_time - start_time
                                print(f"\n[{current_time:.3f}] >> FIRST CHUNK ARRIVED")
                                print(f"               Delay: {delay:.3f}s")
                                if delay < 1.0:
                                    print(f"               Status: GOOD")
                                else:
                                    print(f"               Status: TOO SLOW")

                            if chunk_count % 20 == 0:
                                print(f"[{current_time:.3f}] Chunk #{chunk_count}")

        total_time = time.time() - start_time
        first_chunk_delay = first_chunk_time - start_time if first_chunk_time else 999.0

        print(f"\nResults:")
        print(f"  Total chunks:     {chunk_count}")
        print(f"  Total time:       {total_time:.3f}s")
        print(f"  First chunk delay: {first_chunk_delay:.3f}s")
        print(f"  Avg speed:        {chunk_count/total_time:.1f} chunks/s")

        # Analyze distribution
        if len(chunk_times) >= 20:
            first_10_span = chunk_times[9] - chunk_times[0]
            second_10_span = chunk_times[19] - chunk_times[10]

            print(f"\nTime distribution:")
            print(f"  First 10 chunks:  {first_10_span:.3f}s")
            print(f"  Second 10 chunks: {second_10_span:.3f}s")

            if first_10_span < 0.05 and second_10_span < 0.05:
                print(f"\n[X] NOT true streaming (batch arrival)")
            elif abs(first_10_span - second_10_span) < 0.5:
                print(f"\n[OK] True streaming (even distribution)")
            else:
                print(f"\n[?] Uneven distribution")

        print("\n" + "=" * 80)
        print("Conclusion:")
        if first_chunk_delay > 3.0:
            print("  [X] Backend API has blocking issue")
            print("  >> First chunk delay > 3.0s")
        elif first_chunk_delay > 1.0:
            print("  [!] Backend API may have buffering")
            print("  >> First chunk delay > 1.0s")
        else:
            print("  [OK] Backend API streaming works correctly")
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
    test_backend_api_direct()
