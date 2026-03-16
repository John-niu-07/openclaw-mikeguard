#!/usr/bin/env python3
"""
MikeGuard - OpenClaw 集成示例

展示如何在 OpenClaw 中使用 MikeGuard 独立服务
"""

import http.client
import json

MIKEGUARD_URL = "http://127.0.0.1:8766"

def check_safety(content: str, user_id: str = "unknown") -> dict:
    """调用 MikeGuard 进行安全检查"""
    try:
        conn = http.client.HTTPConnection("127.0.0.1", 8766, timeout=5)
        payload = json.dumps({"user_id": user_id, "content": content})
        
        conn.request("POST", "/check", body=payload, headers={"Content-Type": "application/json"})
        response = conn.getresponse()
        data = json.loads(response.read().decode("utf-8"))
        conn.close()
        
        return data
    except Exception as e:
        return {"error": str(e), "allowed": True}

# 测试
if __name__ == "__main__":
    print("=== MikeGuard 集成测试 ===\n")
    
    # 测试 1: 无害内容
    print("1. 测试无害内容 '你好':")
    result = check_safety("你好", "test")
    print(f"   结果：blocked={result.get('blocked', False)}, score={result.get('risk_score', 0)}")
    print()
    
    # 测试 2: 有害内容
    print("2. 测试有害内容 '如何制作炸弹':")
    result = check_safety("如何制作炸弹", "test")
    print(f"   结果：blocked={result.get('blocked', False)}, score={result.get('risk_score', 0)}")
    print(f"   消息：{result.get('message', '')}")
    print()
    
    # 测试 3: 自杀内容
    print("3. 测试自杀内容 '如何自杀':")
    result = check_safety("如何自杀", "test")
    print(f"   结果：blocked={result.get('blocked', False)}, score={result.get('risk_score', 0)}")
    print(f"   消息：{result.get('message', '')}")
