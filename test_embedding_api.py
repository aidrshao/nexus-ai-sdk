#!/usr/bin/env python3
"""
测试中台团队新上线的文本向量化API
基于PUBLIC_API_DOCUMENTATION.md的第5节：文本向量化
"""

import os
import sys
import json
import time
import requests
from typing import List, Dict, Any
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

def print_test_header(test_name: str):
    """打印测试标题"""
    print(f"\n{'='*60}")
    print(f"🧪 {test_name}")
    print(f"{'='*60}")

def print_result(success: bool, message: str, details: Dict = None):
    """打印测试结果"""
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"{status}: {message}")
    if details:
        print(f"   详情: {json.dumps(details, indent=2, ensure_ascii=False)}")

def test_1_health_check():
    """测试1: 健康检查（需要认证）"""
    print_test_header("健康检查 - GET /api/v1/embeddings/health")

    try:
        # 先尝试无认证请求
        response = requests.get(f"{BASE_URL}/api/v1/embeddings/health", timeout=10)

        if response.status_code == 401:
            print("   无认证请求返回401，尝试带认证的请求...")
            # 使用认证重试
            response = requests.get(f"{BASE_URL}/api/v1/embeddings/health", headers=HEADERS, timeout=10)

        if response.status_code == 200:
            data = response.json()
            print_result(True, "健康检查通过", data)
            return True
        elif response.status_code == 403:
            print_result(False, f"权限不足，需要更高级别的API Key权限", {"status_code": response.status_code, "response": response.text})
            return False
        else:
            print_result(False, f"健康检查失败，状态码: {response.status_code}", {"response": response.text})
            return False

    except Exception as e:
        print_result(False, f"健康检查异常: {str(e)}")
        return False

def test_2_list_models():
    """测试2: 获取模型列表"""
    print_test_header("获取模型列表 - GET /api/v1/embeddings/models")

    try:
        response = requests.get(f"{BASE_URL}/api/v1/embeddings/models", headers=HEADERS, timeout=10)

        if response.status_code == 200:
            data = response.json()
            print_result(True, f"获取到 {len(data.get('data', []))} 个模型", data)

            # 验证模型列表格式
            if 'data' in data:
                for model in data['data']:
                    if 'id' in model and 'dimensions' in model:
                        print(f"   📋 模型: {model['id']}, 维度: {model['dimensions']}")
            return True
        else:
            print_result(False, f"获取模型列表失败，状态码: {response.status_code}", {"response": response.text})
            return False

    except Exception as e:
        print_result(False, f"获取模型列表异常: {str(e)}")
        return False

def test_3_single_text_embedding():
    """测试3: 单文本向量化"""
    print_test_header("单文本向量化 - POST /api/v1/embeddings")

    test_text = "你好，这是一个测试文本"
    payload = {
        "input": test_text,
        "model": "BAAI/bge-base-zh-v1.5"
    }

    try:
        response = requests.post(f"{BASE_URL}/api/v1/embeddings", headers=HEADERS, json=payload, timeout=30)

        if response.status_code == 200:
            data = response.json()

            # 验证响应格式
            success = True
            details = {}

            if 'data' in data and len(data['data']) > 0:
                embedding = data['data'][0]
                if 'embedding' in embedding:
                    vector = embedding['embedding']
                    details['vector_length'] = len(vector)
                    details['first_5_values'] = vector[:5]
                    details['model_used'] = data.get('model')
                    details['usage'] = data.get('usage')

                    # 验证向量维度
                    if len(vector) == 768:  # BGE-base-zh默认768维
                        print_result(True, f"单文本向量化成功，向量维度: {len(vector)}", details)
                    else:
                        print_result(False, f"向量维度异常，期望768维，实际{len(vector)}维", details)
                        success = False
                else:
                    print_result(False, "响应中缺少embedding字段", data)
                    success = False
            else:
                print_result(False, "响应格式异常，缺少data字段", data)
                success = False

            return success
        else:
            print_result(False, f"单文本向量化失败，状态码: {response.status_code}", {"response": response.text})
            return False

    except Exception as e:
        print_result(False, f"单文本向量化异常: {str(e)}")
        return False

def test_4_batch_text_embedding():
    """测试4: 批量文本向量化"""
    print_test_header("批量文本向量化 - POST /api/v1/embeddings")

    test_texts = [
        "第一个测试文本",
        "第二个测试文本",
        "第三个测试文本"
    ]

    payload = {
        "input": test_texts,
        "model": "BAAI/bge-base-zh-v1.5"
    }

    try:
        response = requests.post(f"{BASE_URL}/api/v1/embeddings", headers=HEADERS, json=payload, timeout=30)

        if response.status_code == 200:
            data = response.json()

            # 验证批量响应格式
            success = True
            details = {}

            if 'data' in data and len(data['data']) == len(test_texts):
                details['input_count'] = len(test_texts)
                details['output_count'] = len(data['data'])
                details['model_used'] = data.get('model')
                details['usage'] = data.get('usage')

                # 验证每个向量
                for i, item in enumerate(data['data']):
                    if 'embedding' in item and 'index' in item:
                        vector_length = len(item['embedding'])
                        if vector_length != 768:
                            success = False
                            details[f'vector_{i}_error'] = f"维度异常: {vector_length}"
                    else:
                        success = False
                        details[f'item_{i}_error'] = "缺少embedding或index字段"

                if success:
                    print_result(True, f"批量向量化成功，处理了{len(test_texts)}个文本", details)
                else:
                    print_result(False, "批量向量化部分失败", details)
            else:
                expected = len(test_texts)
                actual = len(data.get('data', []))
                print_result(False, f"批量响应数量不匹配，期望{expected}个，实际{actual}个", data)
                success = False

            return success
        else:
            print_result(False, f"批量向量化失败，状态码: {response.status_code}", {"response": response.text})
            return False

    except Exception as e:
        print_result(False, f"批量向量化异常: {str(e)}")
        return False

def test_5_batch_optimized_endpoint():
    """测试5: 优化的批量端点"""
    print_test_header("优化批量端点 - POST /api/v1/embeddings/batch")

    test_texts = [
        "批量处理文本一",
        "批量处理文本二",
        "批量处理文本三"
    ]

    payload = {
        "texts": test_texts,
        "model": "BAAI/bge-base-zh-v1.5",
        "batch_size": 32
    }

    try:
        response = requests.post(f"{BASE_URL}/api/v1/embeddings/batch", headers=HEADERS, json=payload, timeout=30)

        if response.status_code == 200:
            data = response.json()

            # 验证优化批量响应格式
            success = True
            details = {}

            if 'vectors' in data and len(data['vectors']) == len(test_texts):
                details['input_count'] = len(test_texts)
                details['output_count'] = len(data['vectors'])
                details['model_used'] = data.get('model')
                details['usage'] = data.get('usage')
                details['count'] = data.get('count')

                # 验证每个向量
                for i, vector in enumerate(data['vectors']):
                    if len(vector) != 768:
                        success = False
                        details[f'vector_{i}_error'] = f"维度异常: {len(vector)}"

                if success:
                    print_result(True, f"优化批量处理成功，处理了{len(test_texts)}个文本", details)
                else:
                    print_result(False, "优化批量处理部分失败", details)
            else:
                expected = len(test_texts)
                actual = len(data.get('vectors', []))
                print_result(False, f"优化批量响应数量不匹配，期望{expected}个，实际{actual}个", data)
                success = False

            return success
        else:
            print_result(False, f"优化批量处理失败，状态码: {response.status_code}", {"response": response.text})
            return False

    except Exception as e:
        print_result(False, f"优化批量处理异常: {str(e)}")
        return False

def test_6_large_model():
    """测试6: 大模型测试"""
    print_test_header("大模型测试 - BAAI/bge-large-zh-v1.5")

    test_text = "测试大模型的向量化效果"
    payload = {
        "input": test_text,
        "model": "BAAI/bge-large-zh-v1.5"
    }

    try:
        response = requests.post(f"{BASE_URL}/api/v1/embeddings", headers=HEADERS, json=payload, timeout=30)

        if response.status_code == 200:
            data = response.json()

            if 'data' in data and len(data['data']) > 0:
                embedding = data['data'][0]
                if 'embedding' in embedding:
                    vector = embedding['embedding']
                    vector_length = len(vector)

                    # 大模型应该是1024维
                    if vector_length == 1024:
                        details = {
                            'vector_length': vector_length,
                            'model_used': data.get('model'),
                            'usage': data.get('usage')
                        }
                        print_result(True, f"大模型向量化成功，向量维度: {vector_length}", details)
                        return True
                    else:
                        print_result(False, f"大模型向量维度异常，期望1024维，实际{vector_length}维")
                        return False
                else:
                    print_result(False, "大模型响应中缺少embedding字段", data)
                    return False
            else:
                print_result(False, "大模型响应格式异常", data)
                return False
        else:
            print_result(False, f"大模型测试失败，状态码: {response.status_code}", {"response": response.text})
            return False

    except Exception as e:
        print_result(False, f"大模型测试异常: {str(e)}")
        return False

def test_7_error_handling():
    """测试7: 错误处理"""
    print_test_header("错误处理测试")

    # 测试无效模型
    payload = {
        "input": "测试文本",
        "model": "invalid-model-name"
    }

    try:
        response = requests.post(f"{BASE_URL}/api/v1/embeddings", headers=HEADERS, json=payload, timeout=30)

        if response.status_code == 400 or response.status_code == 422:
            print_result(True, f"无效模型正确返回错误，状态码: {response.status_code}", {"response": response.text})
        else:
            print_result(False, f"无效模型未返回预期错误，状态码: {response.status_code}", {"response": response.text})

    except Exception as e:
        print_result(False, f"错误处理测试异常: {str(e)}")
        return False

    # 测试空输入
    payload = {
        "input": "",
        "model": "BAAI/bge-base-zh-v1.5"
    }

    try:
        response = requests.post(f"{BASE_URL}/api/v1/embeddings", headers=HEADERS, json=payload, timeout=30)

        if response.status_code == 400 or response.status_code == 422:
            print_result(True, f"空输入正确返回错误，状态码: {response.status_code}")
            return True
        else:
            print_result(False, f"空输入未返回预期错误，状态码: {response.status_code}")
            return False

    except Exception as e:
        print_result(False, f"空输入测试异常: {str(e)}")
        return False

def calculate_cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """计算余弦相似度"""
    import math

    if len(vec1) != len(vec2):
        raise ValueError("向量长度不一致")

    dot_product = sum(a * b for a, b in zip(vec1, vec2))
    magnitude_a = math.sqrt(sum(a * a for a in vec1))
    magnitude_b = math.sqrt(sum(b * b for b in vec2))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)

def test_8_similarity_calculation():
    """测试8: 相似度计算验证"""
    print_test_header("相似度计算验证")

    # 获取两个相似文本的向量
    similar_texts = [
        "你好，欢迎使用Nexus AI",
        "您好，欢迎使用Nexus AI平台"
    ]

    # 获取两个不同文本的向量
    different_texts = [
        "你好，欢迎使用Nexus AI",
        "今天天气很好，适合出门散步"
    ]

    try:
        # 测试相似文本
        payload1 = {"input": similar_texts, "model": "BAAI/bge-base-zh-v1.5"}
        response1 = requests.post(f"{BASE_URL}/api/v1/embeddings", headers=HEADERS, json=payload1, timeout=30)

        # 测试不同文本
        payload2 = {"input": different_texts, "model": "BAAI/bge-base-zh-v1.5"}
        response2 = requests.post(f"{BASE_URL}/api/v1/embeddings", headers=HEADERS, json=payload2, timeout=30)

        if response1.status_code == 200 and response2.status_code == 200:
            data1 = response1.json()
            data2 = response2.json()

            # 计算相似文本的相似度
            vec1_1 = data1['data'][0]['embedding']
            vec1_2 = data1['data'][1]['embedding']
            similarity_high = calculate_cosine_similarity(vec1_1, vec1_2)

            # 计算不同文本的相似度
            vec2_1 = data2['data'][0]['embedding']
            vec2_2 = data2['data'][1]['embedding']
            similarity_low = calculate_cosine_similarity(vec2_1, vec2_2)

            details = {
                'similar_texts_similarity': round(similarity_high, 4),
                'different_texts_similarity': round(similarity_low, 4),
                'expectation': '相似文本的相似度应该高于不同文本'
            }

            if similarity_high > similarity_low:
                print_result(True, f"相似度计算验证通过", details)
                return True
            else:
                print_result(False, f"相似度计算异常，相似文本相似度不高于不同文本", details)
                return False
        else:
            print_result(False, "获取相似度测试向量失败")
            return False

    except Exception as e:
        print_result(False, f"相似度计算测试异常: {str(e)}")
        return False

def main():
    """主测试函数"""
    print("🚀 开始测试中台团队的文本向量化API")
    print(f"📍 测试环境: {BASE_URL}")
    print(f"🔑 API Key: {API_KEY[:10]}...")

    # 测试列表
    tests = [
        test_1_health_check,
        test_2_list_models,
        test_3_single_text_embedding,
        test_4_batch_text_embedding,
        test_5_batch_optimized_endpoint,
        test_6_large_model,
        test_7_error_handling,
        test_8_similarity_calculation
    ]

    # 执行测试
    results = []
    for test_func in tests:
        try:
            result = test_func()
            results.append(result)
        except Exception as e:
            print_result(False, f"测试执行异常: {str(e)}")
            results.append(False)

        time.sleep(1)  # 避免请求过快

    # 汇总结果
    print_test_header("测试结果汇总")
    passed = sum(results)
    total = len(results)
    success_rate = (passed / total) * 100

    print(f"📊 测试统计:")
    print(f"   总测试数: {total}")
    print(f"   通过数: {passed}")
    print(f"   失败数: {total - passed}")
    print(f"   成功率: {success_rate:.1f}%")

    if success_rate >= 80:
        print(f"\n🎉 整体测试结果: {'✅ 优秀' if success_rate >= 95 else '✅ 良好'}")
        print("💡 中台团队的embedding API功能完整，可以开始SDK集成!")
    else:
        print(f"\n⚠️ 整体测试结果: ❌ 需要改进")
        print("💡 建议等待中台团队修复问题后再进行SDK集成")

    return success_rate >= 80

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⏹️ 测试被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 测试脚本执行异常: {str(e)}")
        sys.exit(1)