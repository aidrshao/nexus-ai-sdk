"""
流式响应对比测试

这个脚本对比三种实现：
1. 原始SDK实现（iter_lines）
2. 优化SDK实现（iter_bytes + 手动行解析）
3. 直接httpx调用（基准对比）
"""

import time
import sys
import httpx
import json
from nexusai import NexusAIClient
from nexusai._internal._client_optimized import InternalClientOptimized
from nexusai.resources.text import TextResource


def test_original_sdk():
    """测试原始SDK实现"""
    print("\n" + "=" * 80)
    print("测试 1: 原始SDK实现（iter_lines）")
    print("=" * 80)

    client = NexusAIClient()
    messages = [{"role": "user", "content": "请写一篇100字的文章"}]

    start_time = time.time()
    chunk_count = 0
    first_chunk_time = None

    try:
        print(f"[{time.time():.3f}] 开始调用...")

        for chunk in client.text.stream(
            messages=messages,
            model="deepseek-v3.2-exp",
            max_tokens=200
        ):
            chunk_count += 1
            current_time = time.time()

            if chunk_count == 1:
                first_chunk_time = current_time
                print(f"[{current_time:.3f}] ⚡ 首chunk延迟: {current_time - start_time:.3f}秒")

            if chunk_count % 10 == 0:
                print(f"[{current_time:.3f}] Chunk #{chunk_count}")

        total_time = time.time() - start_time
        print(f"\n结果:")
        print(f"  总chunks: {chunk_count}")
        print(f"  总耗时: {total_time:.3f}秒")
        print(f"  首chunk延迟: {first_chunk_time - start_time:.3f}秒")

        return {
            "method": "original_sdk",
            "chunk_count": chunk_count,
            "total_time": total_time,
            "first_chunk_delay": first_chunk_time - start_time if first_chunk_time else 999.0
        }

    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return None


def test_optimized_sdk():
    """测试优化SDK实现"""
    print("\n" + "=" * 80)
    print("测试 2: 优化SDK实现（iter_bytes + 小chunk）")
    print("=" * 80)

    # 使用优化的客户端
    optimized_client = InternalClientOptimized(debug=True)
    text_resource = TextResource(optimized_client)

    messages = [{"role": "user", "content": "请写一篇100字的文章"}]

    # 构建请求
    request_body = {
        "task_type": "text_generation",
        "input": {"messages": messages},
        "model": "deepseek-v3.2-exp",
        "stream": True,
        "config": {"temperature": 0.7, "max_tokens": 200}
    }

    start_time = time.time()
    chunk_count = 0
    first_chunk_time = None

    try:
        print(f"[{time.time():.3f}] 开始调用...")

        for chunk in optimized_client.stream("POST", "/invoke", json_data=request_body):
            chunk_count += 1
            current_time = time.time()

            if chunk_count == 1:
                first_chunk_time = current_time
                print(f"[{current_time:.3f}] ⚡ 首chunk延迟: {current_time - start_time:.3f}秒")

            if chunk_count % 10 == 0:
                print(f"[{current_time:.3f}] Chunk #{chunk_count}")

        total_time = time.time() - start_time
        print(f"\n结果:")
        print(f"  总chunks: {chunk_count}")
        print(f"  总耗时: {total_time:.3f}秒")
        print(f"  首chunk延迟: {first_chunk_time - start_time:.3f}秒")

        optimized_client.close()

        return {
            "method": "optimized_sdk",
            "chunk_count": chunk_count,
            "total_time": total_time,
            "first_chunk_delay": first_chunk_time - start_time if first_chunk_time else 999.0
        }

    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        optimized_client.close()
        return None


def test_raw_httpx():
    """测试直接httpx调用（基准）"""
    print("\n" + "=" * 80)
    print("测试 3: 直接httpx调用（基准对比）")
    print("=" * 80)

    import os
    api_key = os.getenv("NEXUS_API_KEY")
    base_url = os.getenv("NEXUS_BASE_URL", "http://localhost:8000/api/v1")

    request_body = {
        "task_type": "text_generation",
        "input": {"messages": [{"role": "user", "content": "请写一篇100字的文章"}]},
        "model": "deepseek-v3.2-exp",
        "stream": True,
        "config": {"temperature": 0.7, "max_tokens": 200}
    }

    start_time = time.time()
    chunk_count = 0
    first_chunk_time = None

    try:
        print(f"[{time.time():.3f}] 开始调用...")

        with httpx.Client(timeout=httpx.Timeout(connect=5.0, read=None)) as client:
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
                    print(f"❌ HTTP错误: {response.status_code}")
                    return None

                # 使用小chunk读取
                buffer = b""
                for raw_chunk in response.iter_bytes(chunk_size=128):
                    buffer += raw_chunk

                    while b"\n" in buffer:
                        line_bytes, buffer = buffer.split(b"\n", 1)
                        line = line_bytes.strip().decode('utf-8')

                        if not line:
                            continue

                        if line.startswith("data: "):
                            data = line[6:]
                            if data == "[DONE]":
                                break

                            chunk_count += 1
                            current_time = time.time()

                            if chunk_count == 1:
                                first_chunk_time = current_time
                                print(f"[{current_time:.3f}] ⚡ 首chunk延迟: {current_time - start_time:.3f}秒")

                            if chunk_count % 10 == 0:
                                print(f"[{current_time:.3f}] Chunk #{chunk_count}")

        total_time = time.time() - start_time
        print(f"\n结果:")
        print(f"  总chunks: {chunk_count}")
        print(f"  总耗时: {total_time:.3f}秒")
        print(f"  首chunk延迟: {first_chunk_time - start_time:.3f}秒")

        return {
            "method": "raw_httpx",
            "chunk_count": chunk_count,
            "total_time": total_time,
            "first_chunk_delay": first_chunk_time - start_time if first_chunk_time else 999.0
        }

    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def main():
    """运行所有测试并对比结果"""
    print("\n" + "🔬" * 40)
    print("Nexus AI SDK 流式响应性能对比测试")
    print("🔬" * 40)

    results = []

    # 测试1: 原始SDK
    result1 = test_original_sdk()
    if result1:
        results.append(result1)
    time.sleep(2)

    # 测试2: 优化SDK
    result2 = test_optimized_sdk()
    if result2:
        results.append(result2)
    time.sleep(2)

    # 测试3: 直接httpx
    result3 = test_raw_httpx()
    if result3:
        results.append(result3)

    # 对比结果
    print("\n" + "=" * 80)
    print("对比结果汇总")
    print("=" * 80)

    if not results:
        print("❌ 所有测试都失败了")
        return

    print(f"\n{'方法':<20} {'Chunks':<10} {'总耗时(s)':<12} {'首chunk延迟(s)':<15}")
    print("-" * 80)

    for r in results:
        print(f"{r['method']:<20} {r['chunk_count']:<10} {r['total_time']:<12.3f} {r['first_chunk_delay']:<15.3f}")

    # 分析
    print("\n" + "=" * 80)
    print("分析结论")
    print("=" * 80)

    # 找到首chunk延迟最低的
    best = min(results, key=lambda x: x['first_chunk_delay'])
    worst = max(results, key=lambda x: x['first_chunk_delay'])

    print(f"\n最快首chunk响应: {best['method']} ({best['first_chunk_delay']:.3f}s)")
    print(f"最慢首chunk响应: {worst['method']} ({worst['first_chunk_delay']:.3f}s)")

    if best['first_chunk_delay'] < 1.0:
        print(f"\n✅ 最优实现（{best['method']}）已实现真正的流式响应")
        print(f"   首chunk延迟 {best['first_chunk_delay']:.3f}s < 1.0s")
    else:
        print(f"\n❌ 所有实现的首chunk延迟都过高（> 1.0s）")
        print(f"   这表明问题在后端API层面，而非SDK实现")
        print(f"\n推荐行动:")
        print(f"   1. 使用curl直接测试后端API")
        print(f"   2. 检查后端是否真正流式调用AI服务")
        print(f"   3. 检查网络层是否有缓冲（nginx/CDN）")

    # 检查优化效果
    if len(results) >= 2:
        original = next((r for r in results if r['method'] == 'original_sdk'), None)
        optimized = next((r for r in results if r['method'] == 'optimized_sdk'), None)

        if original and optimized:
            improvement = (original['first_chunk_delay'] - optimized['first_chunk_delay']) / original['first_chunk_delay'] * 100
            print(f"\n优化效果:")
            if improvement > 5:
                print(f"   ✅ 优化版本首chunk延迟降低了 {improvement:.1f}%")
            elif improvement < -5:
                print(f"   ⚠️  优化版本反而变慢了 {abs(improvement):.1f}%")
            else:
                print(f"   ➖ 两者性能相当（差异 < 5%）")


if __name__ == "__main__":
    main()
