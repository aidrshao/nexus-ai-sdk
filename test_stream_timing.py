"""
测试脚本：验证SDK流式响应的真实时序

这个脚本会精确测量SDK stream()方法的真实行为：
- 首个chunk的延迟
- chunks到达的时间分布
- 是否真的是流式还是批量返回
"""

import time
import sys
from nexusai import NexusAIClient

def test_stream_timing():
    """测试SDK流式响应的时序特征"""

    print("=" * 80)
    print("Nexus AI SDK 流式响应时序测试")
    print("=" * 80)

    # 初始化客户端
    client = NexusAIClient()

    # 测试用的消息
    test_messages = [
        {"role": "user", "content": "请写一篇200字的文章关于人工智能"}
    ]

    print(f"\n[{time.time():.3f}] 准备调用 client.text.stream()...")
    print(f"测试消息: {test_messages[0]['content']}")
    print("-" * 80)

    start_time = time.time()
    chunk_count = 0
    first_chunk_time = None
    last_chunk_time = start_time
    chunk_times = []

    try:
        print(f"\n[{time.time():.3f}] >> 开始调用 stream()...\n")

        for chunk in client.text.stream(
            messages=test_messages,
            model="deepseek-v3.2-exp",
            temperature=0.7,
            max_tokens=500
        ):
            chunk_count += 1
            current_time = time.time()
            elapsed_from_start = current_time - start_time
            elapsed_from_last = current_time - last_chunk_time

            # 记录第一个chunk
            if chunk_count == 1:
                first_chunk_time = current_time
                first_chunk_delay = elapsed_from_start
                print(f"[{current_time:.3f}] >> 首个CHUNK到达！")
                print(f"                延迟: {first_chunk_delay:.3f}秒")
                print(f"                预期: < 1.0秒（真正流式）")
                if first_chunk_delay > 1.0:
                    print(f"                >> 警告: 延迟过高，可能存在阻塞")
                print()

            # 记录时间戳
            chunk_times.append(elapsed_from_start)

            # 每5个chunk报告一次
            if chunk_count % 5 == 0:
                print(f"[{current_time:.3f}] Chunk #{chunk_count:4d} | "
                      f"总耗时: {elapsed_from_start:6.3f}s | "
                      f"距上次: {elapsed_from_last:6.3f}s")

            last_chunk_time = current_time

        total_time = time.time() - start_time

        print("\n" + "=" * 80)
        print("测试完成 - 统计结果")
        print("=" * 80)
        print(f"总chunks数量:     {chunk_count}")
        print(f"总耗时:          {total_time:.3f}秒")
        print(f"首chunk延迟:     {first_chunk_delay:.3f}秒")
        print(f"平均chunk间隔:    {(total_time / chunk_count):.3f}秒")

        # 分析时间分布
        if len(chunk_times) > 10:
            # 检查前10个chunks的到达时间
            first_10_time_span = chunk_times[9] - chunk_times[0]
            # 检查中间10个chunks
            mid_start = len(chunk_times) // 2 - 5
            mid_10_time_span = chunk_times[mid_start + 9] - chunk_times[mid_start]

            print(f"\n时间分布分析:")
            print(f"  前10个chunks耗时:   {first_10_time_span:.3f}秒")
            print(f"  中间10个chunks耗时:  {mid_10_time_span:.3f}秒")

            # 判断是否为真正的流式
            if first_chunk_delay > 1.0:
                print(f"\n[X] 结论: 不是真正的流式响应")
                print(f"   原因: 首chunk延迟过高 ({first_chunk_delay:.3f}s > 1.0s)")
            elif first_10_time_span < 0.01:
                print(f"\n[X] 结论: 不是真正的流式响应")
                print(f"   原因: 前10个chunks瞬间到达 ({first_10_time_span:.3f}s < 0.01s)")
                print(f"   这表明chunks是在生成完成后批量返回的")
            else:
                print(f"\n[OK] 结论: 可能是真正的流式响应")
                print(f"   首chunk延迟: {first_chunk_delay:.3f}s < 1.0s")
                print(f"   chunks均匀分布")

    except Exception as e:
        print(f"\n[X] 测试失败: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 80)


if __name__ == "__main__":
    test_stream_timing()
