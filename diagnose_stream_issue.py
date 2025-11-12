#!/usr/bin/env python3
"""
流式响应问题快速诊断脚本

这个脚本会自动运行所有诊断测试，并给出明确的结论：
- 问题是否在SDK层面
- 问题是否在后端API层面
- 问题是否在网络层面
- 推荐的解决方案
"""

import time
import sys
import os
import subprocess
import httpx
import json
from typing import Optional, Dict


class Colors:
    """终端颜色"""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'


def print_section(title: str):
    """打印章节标题"""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'=' * 80}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{title.center(80)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'=' * 80}{Colors.ENDC}\n")


def print_success(msg: str):
    print(f"{Colors.OKGREEN}✅ {msg}{Colors.ENDC}")


def print_error(msg: str):
    print(f"{Colors.FAIL}❌ {msg}{Colors.ENDC}")


def print_warning(msg: str):
    print(f"{Colors.WARNING}⚠️  {msg}{Colors.ENDC}")


def print_info(msg: str):
    print(f"{Colors.OKBLUE}ℹ️  {msg}{Colors.ENDC}")


def test_raw_backend_api() -> Optional[Dict]:
    """
    测试后端API的原始性能（使用httpx）

    这会绕过SDK，直接测试后端API是否真正流式
    """
    print_section("诊断1: 测试后端API原始性能")

    api_key = os.getenv("NEXUS_API_KEY")
    base_url = os.getenv("NEXUS_BASE_URL", "http://localhost:8000/api/v1")

    if not api_key:
        print_error("未找到 NEXUS_API_KEY 环境变量")
        return None

    print_info(f"测试端点: {base_url}/invoke")
    print_info("测试方法: httpx.stream() + iter_bytes(64)")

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
        print(f"\n[{time.time():.3f}] 开始请求...")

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
                    print_error(f"HTTP错误: {response.status_code} - {response.text}")
                    return None

                print_success(f"HTTP连接建立 (状态码: {response.status_code})")

                # 使用小chunk读取
                buffer = b""
                for raw_chunk in response.iter_bytes(chunk_size=64):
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
                            elapsed = current_time - start_time
                            chunk_times.append(elapsed)

                            if chunk_count == 1:
                                first_chunk_time = current_time
                                delay = current_time - start_time
                                print(f"\n[{current_time:.3f}] ⚡ 首个chunk到达")
                                print(f"               延迟: {delay:.3f}秒", end="")

                                if delay < 0.5:
                                    print(f" {Colors.OKGREEN}(优秀){Colors.ENDC}")
                                elif delay < 1.0:
                                    print(f" {Colors.OKGREEN}(良好){Colors.ENDC}")
                                elif delay < 3.0:
                                    print(f" {Colors.WARNING}(可接受){Colors.ENDC}")
                                else:
                                    print(f" {Colors.FAIL}(过慢){Colors.ENDC}")

                            if chunk_count % 20 == 0:
                                print(f"[{current_time:.3f}] Chunk #{chunk_count}")

        total_time = time.time() - start_time
        first_chunk_delay = first_chunk_time - start_time if first_chunk_time else 999.0

        print(f"\n{Colors.BOLD}结果汇总:{Colors.ENDC}")
        print(f"  总chunks:     {chunk_count}")
        print(f"  总耗时:       {total_time:.3f}秒")
        print(f"  首chunk延迟:  {first_chunk_delay:.3f}秒")
        print(f"  平均速度:     {chunk_count/total_time:.1f} chunks/秒")

        # 分析时间分布
        if len(chunk_times) >= 20:
            first_10_span = chunk_times[9] - chunk_times[0]
            second_10_span = chunk_times[19] - chunk_times[10]

            print(f"\n  前10个chunks耗时:   {first_10_span:.3f}秒")
            print(f"  第11-20个chunks耗时: {second_10_span:.3f}秒")

            # 判断是否均匀分布
            if first_10_span < 0.05 and second_10_span < 0.05:
                print_error("  ❌ Chunks呈现批量到达模式（不是真正流式）")
            elif abs(first_10_span - second_10_span) < 0.5:
                print_success("  ✅ Chunks均匀分布（真正流式）")
            else:
                print_warning("  ⚠️  Chunks分布不均匀")

        return {
            "success": True,
            "chunk_count": chunk_count,
            "total_time": total_time,
            "first_chunk_delay": first_chunk_delay,
            "avg_speed": chunk_count / total_time if total_time > 0 else 0,
            "chunk_times": chunk_times
        }

    except httpx.ConnectError as e:
        print_error(f"连接失败: {e}")
        print_warning("可能原因: 后端服务未启动或URL配置错误")
        return None
    except Exception as e:
        print_error(f"测试失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def test_sdk_performance() -> Optional[Dict]:
    """测试SDK性能"""
    print_section("诊断2: 测试SDK性能")

    try:
        from nexusai import NexusAIClient

        print_info("使用Nexus AI SDK客户端")

        client = NexusAIClient()
        messages = [{"role": "user", "content": "请写一篇100字的文章"}]

        start_time = time.time()
        chunk_count = 0
        first_chunk_time = None
        chunk_times = []

        print(f"\n[{time.time():.3f}] 开始调用 client.text.stream()...")

        for chunk in client.text.stream(
            messages=messages,
            model="deepseek-v3.2-exp",
            max_tokens=300
        ):
            chunk_count += 1
            current_time = time.time()
            elapsed = current_time - start_time
            chunk_times.append(elapsed)

            if chunk_count == 1:
                first_chunk_time = current_time
                delay = current_time - start_time
                print(f"\n[{current_time:.3f}] ⚡ 首个chunk到达")
                print(f"               延迟: {delay:.3f}秒", end="")

                if delay < 1.0:
                    print(f" {Colors.OKGREEN}(良好){Colors.ENDC}")
                elif delay < 3.0:
                    print(f" {Colors.WARNING}(可接受){Colors.ENDC}")
                else:
                    print(f" {Colors.FAIL}(过慢){Colors.ENDC}")

            if chunk_count % 20 == 0:
                print(f"[{current_time:.3f}] Chunk #{chunk_count}")

        total_time = time.time() - start_time
        first_chunk_delay = first_chunk_time - start_time if first_chunk_time else 999.0

        print(f"\n{Colors.BOLD}结果汇总:{Colors.ENDC}")
        print(f"  总chunks:     {chunk_count}")
        print(f"  总耗时:       {total_time:.3f}秒")
        print(f"  首chunk延迟:  {first_chunk_delay:.3f}秒")
        print(f"  平均速度:     {chunk_count/total_time:.1f} chunks/秒")

        return {
            "success": True,
            "chunk_count": chunk_count,
            "total_time": total_time,
            "first_chunk_delay": first_chunk_delay,
            "avg_speed": chunk_count / total_time if total_time > 0 else 0,
            "chunk_times": chunk_times
        }

    except ImportError as e:
        print_error(f"无法导入SDK: {e}")
        return None
    except Exception as e:
        print_error(f"测试失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def analyze_results(backend_result: Optional[Dict], sdk_result: Optional[Dict]):
    """分析诊断结果并给出结论"""
    print_section("诊断结果分析")

    if not backend_result and not sdk_result:
        print_error("所有测试都失败了，无法进行分析")
        return

    # 判断标准
    GOOD_DELAY = 1.0      # < 1秒为优秀
    ACCEPTABLE_DELAY = 3.0  # < 3秒为可接受

    print(f"{Colors.BOLD}性能对比:{Colors.ENDC}\n")
    print(f"{'测试':<20} {'首chunk延迟(s)':<15} {'总chunks':<10} {'评级':<10}")
    print("-" * 70)

    if backend_result:
        delay = backend_result['first_chunk_delay']
        rating = "优秀" if delay < GOOD_DELAY else ("良好" if delay < ACCEPTABLE_DELAY else "过慢")
        color = Colors.OKGREEN if delay < GOOD_DELAY else (Colors.WARNING if delay < ACCEPTABLE_DELAY else Colors.FAIL)
        print(f"{'后端API(直接测试)':<20} {delay:<15.3f} {backend_result['chunk_count']:<10} {color}{rating}{Colors.ENDC}")

    if sdk_result:
        delay = sdk_result['first_chunk_delay']
        rating = "优秀" if delay < GOOD_DELAY else ("良好" if delay < ACCEPTABLE_DELAY else "过慢")
        color = Colors.OKGREEN if delay < GOOD_DELAY else (Colors.WARNING if delay < ACCEPTABLE_DELAY else Colors.FAIL)
        print(f"{'SDK (client.text)':<20} {delay:<15.3f} {sdk_result['chunk_count']:<10} {color}{rating}{Colors.ENDC}")

    # 结论
    print(f"\n{Colors.BOLD}{Colors.OKCYAN}{'=' * 80}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.OKCYAN}诊断结论{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.OKCYAN}{'=' * 80}{Colors.ENDC}\n")

    if backend_result and sdk_result:
        backend_delay = backend_result['first_chunk_delay']
        sdk_delay = sdk_result['first_chunk_delay']

        # 场景1: 两者都快（< 1秒）
        if backend_delay < GOOD_DELAY and sdk_delay < GOOD_DELAY:
            print_success("✅ 流式响应工作正常！")
            print_info("  后端API和SDK都实现了真正的流式响应")
            print_info(f"  后端延迟: {backend_delay:.3f}s, SDK延迟: {sdk_delay:.3f}s")
            print("\n推荐行动: 无需修复")

        # 场景2: 后端慢，SDK也慢（相差不大）
        elif backend_delay > ACCEPTABLE_DELAY and abs(backend_delay - sdk_delay) < 1.0:
            print_error("❌ 问题根源: 后端API")
            print_info("  证据: 直接测试后端API也显示高延迟")
            print_info(f"  后端延迟: {backend_delay:.3f}s")
            print_info(f"  SDK延迟:  {sdk_delay:.3f}s (相差 < 1s)")
            print("\n推荐行动:")
            print("  1. 检查后端是否真正流式调用AI服务")
            print("  2. 检查后端是否有缓冲逻辑")
            print("  3. 确认Uvicorn配置（使用httptools而非h11）")
            print("  4. 检查AI服务商SDK的流式配置")

        # 场景3: 后端快，SDK慢（SDK问题）
        elif backend_delay < GOOD_DELAY and sdk_delay > backend_delay + 1.0:
            print_error("❌ 问题根源: SDK实现")
            print_info("  证据: 后端API流式正常，但SDK存在额外延迟")
            print_info(f"  后端延迟: {backend_delay:.3f}s")
            print_info(f"  SDK延迟:  {sdk_delay:.3f}s (慢了 {sdk_delay - backend_delay:.3f}s)")
            print("\n推荐行动:")
            print("  1. 使用优化版SDK (InternalClientOptimized)")
            print("  2. 或临时使用直接httpx调用")
            print("  3. 等待SDK修复")

        # 场景4: 两者都慢但SDK更慢（双重问题）
        elif backend_delay > ACCEPTABLE_DELAY and sdk_delay > backend_delay + 1.0:
            print_error("❌ 问题根源: 后端API + SDK实现")
            print_info("  证据: 后端和SDK都存在问题")
            print_info(f"  后端延迟: {backend_delay:.3f}s")
            print_info(f"  SDK延迟:  {sdk_delay:.3f}s (慢了 {sdk_delay - backend_delay:.3f}s)")
            print("\n推荐行动:")
            print("  1. 优先修复后端API（影响更大）")
            print("  2. 同时优化SDK实现")

        else:
            print_warning("⚠️  诊断结果不确定")
            print_info(f"  后端延迟: {backend_delay:.3f}s")
            print_info(f"  SDK延迟:  {sdk_delay:.3f}s")
            print_info("  需要更多测试数据")

    elif backend_result:
        backend_delay = backend_result['first_chunk_delay']
        if backend_delay > ACCEPTABLE_DELAY:
            print_error("❌ 问题根源: 后端API")
            print_info(f"  后端延迟: {backend_delay:.3f}s")
        else:
            print_success("✅ 后端API工作正常")
            print_warning("  但SDK测试失败，无法完整诊断")

    elif sdk_result:
        sdk_delay = sdk_result['first_chunk_delay']
        if sdk_delay > ACCEPTABLE_DELAY:
            print_error("❌ SDK存在高延迟")
            print_info(f"  SDK延迟: {sdk_delay:.3f}s")
            print_warning("  但无法测试后端API，无法确定根源")
        else:
            print_success("✅ SDK工作正常")

    # 附加建议
    print(f"\n{Colors.BOLD}附加建议:{Colors.ENDC}")
    print("1. 使用curl直接测试后端API验证诊断结果")
    print("2. 检查网络层是否有nginx/CDN缓冲")
    print("3. 查看后端日志确认AI服务调用方式")
    print("4. 如需帮助，请将诊断结果发送给Nexus AI团队")


def main():
    """主函数"""
    print(f"\n{Colors.BOLD}{Colors.HEADER}")
    print("╔" + "═" * 78 + "╗")
    print("║" + "Nexus AI SDK 流式响应问题快速诊断工具".center(78) + "║")
    print("║" + "v1.0".center(78) + "║")
    print("╚" + "═" * 78 + "╝")
    print(f"{Colors.ENDC}")

    print_info("这个工具会自动诊断流式响应问题的根本原因")
    print_info("诊断时间: 约2-3分钟")

    # 检查环境变量
    if not os.getenv("NEXUS_API_KEY"):
        print_error("\n未找到 NEXUS_API_KEY 环境变量")
        print_info("请设置: export NEXUS_API_KEY='your_key'")
        sys.exit(1)

    # 运行诊断
    backend_result = test_raw_backend_api()
    time.sleep(2)  # 等待2秒避免请求过快

    sdk_result = test_sdk_performance()

    # 分析结果
    analyze_results(backend_result, sdk_result)

    print(f"\n{Colors.BOLD}{'=' * 80}{Colors.ENDC}")
    print(f"{Colors.BOLD}诊断完成{Colors.ENDC}")
    print(f"{Colors.BOLD}{'=' * 80}{Colors.ENDC}\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.WARNING}诊断被用户中断{Colors.ENDC}")
        sys.exit(0)
