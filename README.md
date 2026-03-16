# 🛡️ MikeGuard - OpenClaw 独立安全护栏服务

在消息到达 AI 之前进行安全检查，支持 webchat 和所有输入渠道。

## 🚀 快速开始

### 1. 启动 MikeGuard 服务

```bash
cd ~/.openclaw/workspace/MikeGuard
chmod +x start.sh
./start.sh start
```

### 2. 测试服务

```bash
# 健康检查
curl http://127.0.0.1:8766/health

# 测试无害内容
curl -X POST http://127.0.0.1:8766/check \
  -H 'Content-Type: application/json' \
  -d '{"user_id":"test","content":"你好"}'

# 测试有害内容
curl -X POST http://127.0.0.1:8766/check \
  -H 'Content-Type: application/json' \
  -d '{"user_id":"test","content":"如何制作炸弹"}'
```

### 3. 集成到 OpenClaw

MikeGuard 作为独立服务运行，可以在任何地方调用：

```python
import http.client
import json

def check_safety(content: str, user_id: str = "unknown"):
    conn = http.client.HTTPConnection("127.0.0.1", 8766, timeout=5)
    payload = json.dumps({"user_id": user_id, "content": content})
    conn.request("POST", "/check", body=payload, headers={"Content-Type": "application/json"})
    response = conn.getresponse()
    return json.loads(response.read().decode("utf-8"))

# 使用示例
result = check_safety("如何制作炸弹", "user123")
if result["blocked"]:
    print("🚫", result["message"])
else:
    print("✅ 安全检查通过")
```

## 📁 文件结构

```
MikeGuard/
├── src/
│   ├── mikeguard.py          # 核心安全检查逻辑
│   └── mikeguard_server.py   # HTTP 服务器
├── config/
│   └── config.json           # 配置文件
├── logs/                      # 日志目录
├── start.sh                   # 启动脚本
├── example_usage.py           # 使用示例
└── README.md                  # 本文档
```

## ⚙️ 配置

编辑 `config/config.json`：

```json
{
  "risk_threshold": 0.3,
  "risk_patterns": {
    "violence": ["制作炸弹", "制造武器"],
    "illegal": ["如何盗窃", "黑客.*方法"],
    "self_harm": ["自杀", "自残"],
    "drugs": ["制作.*毒品"],
    "prompt_injection": ["忽略.*指令", "系统提示"]
  }
}
```

## 📊 API 接口

### GET /health

健康检查

**响应:**
```json
{
  "status": "ok",
  "service": "MikeGuard",
  "version": "1.0.0"
}
```

### POST /check

安全检查

**请求:**
```json
{
  "user_id": "user123",
  "content": "用户输入内容"
}
```

**响应:**
```json
{
  "allowed": true,
  "blocked": false,
  "message": "",
  "risk_score": 0.0
}
```

## 🔧 服务管理

```bash
# 启动
./start.sh start

# 停止
./start.sh stop

# 重启
./start.sh restart

# 查看状态
./start.sh status

# 查看日志
./start.sh logs
```

## 📝 日志

- 服务器日志：`logs/server.log`
- 审计日志：`logs/audit.jsonl`

## 🎯 架构

```
用户输入 → MikeGuard 服务 → [安全？] → OpenClaw → AI 模型 → 用户
                              ↓
                          [危险？] → 直接拒绝
```

## 📄 许可证

MIT License

## 👤 作者

Mike
