#!/usr/bin/env python3
"""
详细测试embedding API，包括权限验证
"""

import os
import sys
import json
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

def test_embedding_with_auth():
    """测试embedding API的认证和权限"""
    print("🔐 测试Embedding API认证和权限")
    print(f"🔑 使用API Key: {API_KEY[:15]}...")

    # 测试健康检查（带认证）
    print("\n1️⃣ 测试健康检查（带认证）")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/embeddings/health", headers=HEADERS, timeout=10)
        print(f"   状态码: {response.status_code}")
        print(f"   响应: {response.text}")

        if response.status_code == 200:
            print("   ✅ 健康检查成功")
        elif response.status_code == 403:
            print("   ❌ 权限不足 - 需要embedding功能的特殊权限")
        else:
            print(f"   ⚠️ 其他状态: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 异常: {e}")

    # 测试模型列表（带认证）
    print("\n2️⃣ 测试模型列表（带认证）")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/embeddings/models", headers=HEADERS, timeout=10)
        print(f"   状态码: {response.status_code}")
        print(f"   响应: {response.text}")

        if response.status_code == 200:
            data = response.json()
            print("   ✅ 模型列表获取成功")
            if 'data' in data:
                for model in data['data']:
                    print(f"      📋 {model.get('id', 'Unknown')}: {model.get('dimensions', 'Unknown')}维")
        elif response.status_code == 403:
            print("   ❌ 权限不足 - 需要embedding功能的特殊权限")
        else:
            print(f"   ⚠️ 其他状态: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 异常: {e}")

    # 测试单文本向量化（带认证）
    print("\n3️⃣ 测试单文本向量化（带认证）")
    payload = {
        "input": "测试文本",
        "model": "BAAI/bge-base-zh-v1.5"
    }
    try:
        response = requests.post(f"{BASE_URL}/api/v1/embeddings", headers=HEADERS, json=payload, timeout=30)
        print(f"   状态码: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            print("   ✅ 向量化成功")
            if 'data' in data and len(data['data']) > 0:
                vector = data['data'][0]['embedding']
                print(f"      📊 向量维度: {len(vector)}")
                print(f"      🎯 前5个值: {vector[:5]}")
                print(f"      📈 使用模型: {data.get('model')}")
                print(f"      🔢 Token使用: {data.get('usage')}")
            return True
        elif response.status_code == 403:
            print("   ❌ 权限不足 - 需要embedding功能的特殊权限")
            print(f"   详细信息: {response.text}")
            return False
        else:
            print(f"   ⚠️ 其他状态: {response.status_code}")
            print(f"   响应: {response.text}")
            return False
    except Exception as e:
        print(f"   ❌ 异常: {e}")
        return False

def test_with_different_api_key():
    """测试是否需要不同的API Key"""
    print("\n🔍 API Key权限分析")

    current_key = API_KEY
    print(f"当前API Key格式: {current_key[:10]}...{current_key[-5:]}")
    print(f"当前API Key长度: {len(current_key)}")

    # 检查API Key格式
    if current_key.startswith("nxs_prod_admin_"):
        print("✅ 检测到管理员API Key格式")
    elif current_key.startswith("nxs_prod_"):
        print("⚠️ 检测到生产API Key格式（可能不包含embedding权限）")
    elif current_key.startswith("nxs_"):
        print("⚠️ 检测到标准API Key格式")
    else:
        print("❌ API Key格式异常")

    # 测试基础权限
    print("\n🧪 验证基础API权限:")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/sessions", headers=HEADERS, timeout=10)
        if response.status_code == 200:
            print("   ✅ 会话API - 有权限")
        else:
            print(f"   ❌ 会话API - 状态码: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 会话API - 异常: {e}")

    try:
        response = requests.get(f"{BASE_URL}/api/v1/files", headers=HEADERS, timeout=10)
        if response.status_code == 200:
            print("   ✅ 文件API - 有权限")
        else:
            print(f"   ❌ 文件API - 状态码: {response.status_code}")
    except Exception as e:
        print(f"   ❌ 文件API - 异常: {e}")

def check_embedding_documentation():
    """检查embedding功能是否需要特殊权限"""
    print("\n📚 Embedding权限要求分析")
    print("根据PUBLIC_API_DOCUMENTATION.md:")
    print("1. Embedding API位于第5节：文本向量化")
    print("2. 文档中提到需要Authorization: Bearer YOUR_API_KEY")
    print("3. 可能需要特殊的embedding权限或更高级别的API Key")
    print("\n💡 建议:")
    print("1. 确认当前API Key是否包含embedding功能权限")
    print("2. 可能需要向中台团队申请embedding功能的特殊权限")
    print("3. 或者需要升级到包含embedding功能的API Key级别")

def main():
    print("🚀 Embedding API 详细权限测试")
    print(f"📍 测试环境: {BASE_URL}")

    # 检查API Key
    if not API_KEY:
        print("❌ 未找到API Key，请检查.env文件")
        return False

    # 执行测试
    embedding_success = test_embedding_with_auth()
    test_with_different_api_key()
    check_embedding_documentation()

    print("\n📊 测试总结:")
    if embedding_success:
        print("🎉 Embedding API功能正常，可以开始SDK开发！")
        return True
    else:
        print("⚠️ Embedding API权限不足，需要解决权限问题")
        print("\n🔧 解决方案:")
        print("1. 联系中台团队确认embedding功能的权限要求")
        print("2. 申请包含embedding功能的API Key")
        print("3. 或者确认当前API Key是否需要额外配置")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)