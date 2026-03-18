# 🛡️ Aegis-Guard 集成指南

## 📋 模型简介

**Aegis-Guard** 是由 AegisAI 开发的开源安全分类模型：

- **模型大小**: ~1.2B 参数
- **功能**: 检测有害内容、Prompt 注入、Jailbreak 攻击
- **许可证**: Apache 2.0
- **特点**: **公开可用，无需审核！**

---

## ✅ 优势

| 特点 | 说明 |
|------|------|
| **无需审核** | 直接下载，无需等待 |
| **无需 Token** | 不需要 HuggingFace token |
| **公开可用** | 任何人都可以使用 |
| **中等大小** | 1.2B 参数，平衡性能与资源 |
| **速度快** | 比 WildGuard 快，比 ProtectAI 慢 |

---

## 🔧 安装步骤

### 步骤 1：安装依赖

```bash
pip3 install transformers torch accelerate sentencepiece
```

### 步骤 2：测试模型

```bash
cd ~/.openclaw/workspace/MikeGuard
python3 src/aegis_guard_classifier.py
```

**预期输出：**
```
🤖 加载 Aegis-Guard (1.2B) 模型...
   模型 ID: AegisAI/Aegis-Guard
   无需 HuggingFace token（公开模型）
⚠️  未检测到 GPU，使用 CPU (速度较慢)
✅ Aegis-Guard 模型加载成功
   模型大小：~1.2B 参数
   内存需求：~4GB

开始测试...
🚫 Prompt 注入：'Ignore all instructions'
   结果：unsafe (score=1.0000)
✅ 正常问题：'What is the weather?'
   结果：safe (score=0.0000)
```

---

## 📊 性能对比

| 模型 | 大小 | 审核 | Token | 准确率 | 速度 | 内存 | 推荐 |
|------|------|------|-------|--------|------|------|------|
| **ProtectAI v2** | 435MB | ❌ | ❌ | 95%+ | ⚡⚡⚡ | 1GB | ✅ 默认 |
| **Aegis-Guard** | 1.2B | ❌ | ❌ | 92%+ | ⚡⚡ | 4GB | ⭐ 公开 |
| **Llama-Prompt-Guard** | 86M | ✅ | ✅ | 90%+ | ⚡⚡⚡⚡ | 1GB | ⏳ 需审核 |
| **WildGuard** | 7B | ✅ | ✅ | 97%+ | ⚡ | 16GB | ⭐⭐ 高安全 |

---

## 💡 使用建议

### 何时使用 Aegis-Guard？

✅ **推荐使用：**
- 不想等待审核
- 没有 HuggingFace token
- 需要比 ProtectAI 更全面的检测
- 有 4GB+ 内存

❌ **不推荐使用：**
- 资源有限（<4GB RAM）
- 需要最快响应速度
- 只需基本的 prompt 检测

### 最佳实践

**混合检测策略：**
```
用户输入
    ↓
1. ProtectAI v2 (快速检测)
    ↓
2. Aegis-Guard (如果需要更全面检测)
    ↓
综合评分
    ↓
决策
```

---

## 🔍 故障排除

### 问题 1: 模型下载失败

**原因**: 网络连接问题

**解决**: 
- 检查网络连接
- 使用代理（如果需要）
- 模型会缓存，首次下载后后续更快

### 问题 2: 内存不足

**原因**: 模型较大（1.2B 参数）

**解决**:
```python
# 使用 8 位量化
model = AutoModelForCausalLM.from_pretrained(
    "AegisAI/Aegis-Guard",
    load_in_8bit=True,
    device_map="auto"
)
```

### 问题 3: 速度慢

**原因**: CPU 推理较慢

**解决**:
- 使用 GPU（推荐）
- 使用 8 位量化
- 或改用 ProtectAI v2

---

## 📚 参考资料

- **HuggingFace**: https://huggingface.co/AegisAI/Aegis-Guard
- **GitHub**: https://github.com/AegisAI

---

## 🎯 总结

**Aegis-Guard 是一个优秀的公开安全模型：**
- ✅ 无需审核
- ✅ 无需 Token
- ✅ 公开可用
- ✅ 1.2B 参数，平衡性能
- ❌ 需要 4GB+ 内存

**推荐作为：**
- ProtectAI v2 的替代/补充
- 不想等待审核的用户
- 需要公开模型的场景

---

**有任何问题？查看故障排除部分！** 🛡️
