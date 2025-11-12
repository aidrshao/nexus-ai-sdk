#!/usr/bin/env python3
"""
测试基础API端点，确认中台服务状态
"""

import os
import sys
import requests
from dotenv import load_dotenv

# Windows UTF-8 编码修复
if sys.platform == "win32":
    import codecs
    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.detach())
    sys.stderr = codecs.getwriter("utf-8")(sys.stderr.detach())

# 加载环境变量
load_dotenv()

# API配置
BASE_URL = "https://nexus-ai.juncai-ai.com"
API_KEY = os.getenv("NEXUS_API_KEY")

# 请求头
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

def test_basic_endpoints():
    """测试基础端点"""
    print("🔍 测试基础API端点状态...")

    endpoints = [
        ("健康检查", "GET", "/health"),
        ("API根路径", "GET", "/api/v1"),
        ("会话列表", "GET", "/api/v1/sessions"),
        ("文件列表", "GET", "/api/v1/files"),
        ("知识库列表", "GET", "/api/v1/knowledge-bases"),
        ("Embedding健康检查", "GET", "/api/v1/embeddings/health"),
        ("Embedding模型列表", "GET", "/api/v1/embeddings/models"),
    ]

    for name, method, endpoint in endpoints:
        try:
            url = f"{BASE_URL}{endpoint}"
            print(f"\n📍 测试 {name}: {method} {endpoint}")

            if method == "GET":
                if "embeddings" in endpoint:
                    # embedding端点可能不需要认证或需要特殊处理
                    response = requests.get(url, timeout=10)
                else:
                    response = requests.get(url, headers=HEADERS, timeout=10)

            print(f"   状态码: {response.status_code}")
            print(f"   响应头: {dict(response.headers)}")

            if response.status_code == 200:
                try:
                    data = response.json()
                    print(f"   ✅ 成功: {type(data)} 响应")
                    if isinstance(data, dict) and len(str(data)) < 500:
                        print(f"   数据预览: {data}")
                except:
                    print(f"   ✅ 成功: 非JSON响应")
            elif response.status_code == 401:
                print(f"   ⚠️ 认证问题")
            elif response.status_code == 404:
                print(f"   ⚠️ 端点不存在")
            elif response.status_code == 502:
                print(f"   ❌ 服务不可用 (502 Bad Gateway)")
            else:
                print(f"   ⚠️ 其他状态: {response.text[:200]}")

        except requests.exceptions.Timeout:
            print(f"   ❌ 请求超时")
        except requests.exceptions.ConnectionError:
            print(f"   ❌ 连接错误")
        except Exception as e:
            print(f"   ❌ 异常: {str(e)}")

def test_working_api():
    """测试一个已知工作的API"""
    print("\n🧪 测试已知工作的API端点...")

    # 测试文本生成API（应该是工作的）
    payload = {
        "task_type": "text_generation",
        "input": {
            "prompt": "你好"
        }
    }

    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/invoke",
            headers=HEADERS,
            json=payload,
            timeout=30
        )

        print(f"📍 文本生成API状态码: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            print("✅ 文本生成API正常工作")
            print(f"   响应类型: {data.get('status', 'unknown')}")
            if 'output' in data:
                print(f"   输出预览: {str(data['output'])[:100]}...")
        else:
            print(f"⚠️ 文本生成API响应: {response.text[:200]}")

    except Exception as e:
        print(f"❌ 文本生成API异常: {str(e)}")

if __name__ == "__main__":
    print("🚀 中台API服务状态检查")
    print(f"📍 测试环境: {BASE_URL}")
    print(f"🔑 API Key: {API_KEY[:10]}..." if API_KEY else "❌ 未找到API Key")

    test_basic_endpoints()
    test_working_api()

    print("\n📋 总结:")
    print("1. 如果embedding端点返回502，说明embedding服务可能还未部署")
    print("2. 如果基础API正常，说明主服务在线，只是embedding模块有问题")
    print("3. 建议联系中台团队确认embedding服务部署状态")