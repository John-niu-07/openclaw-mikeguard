# 🛡️ Llama-Prompt-Guard-2-86M 集成指南

## 📋 模型简介

**Llama-Prompt-Guard-2-86M** 是由 Meta AI 开发的超小型 Prompt 注入检测模型：

- **模型大小**: 86M 参数（~170MB）
- **架构**: DeBERTa-xsmall
- **用途**: 专门检测 Prompt 注入和 Jailbreak 攻击
- **速度**: 非常快（比 ProtectAI v2 快 2-3 倍）
- **内存**: 只需 1GB
- **许可证**: Llama Community License

---

## ⚠️ 前置要求

### 1. HuggingFace 账号

需要接受 Meta 使用条款：

1. 访问：https://huggingface.co/meta-llama/Llama-Prompt-Guard-2-86M
2. 登录或注册 HuggingFace 账号
3. 点击 "Agree" 接受使用条款

### 2. 获取 Access Token

1. 访问：https://huggingface.co/settings/tokens
2. 创建 Read 类型 token
3. 复制 token

### 3. 硬件要求

| 配置 | 要求 |
|------|------|
| **内存** | 2GB RAM |
| **GPU** | 不需要（CPU 就很快） |
| **存储** | 500MB 可用空间 |

---

## 🔧 配置步骤

### 步骤 1：设置环境变量

```bash
export HF_TOKEN=hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### 步骤 2：测试模型

```bash
cd ~/.openclaw/workspace/MikeGuard
export HF_TOKEN=hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
python3 src/llama_prompt_guard_classifier.py
```

**预期输出：**
```
🤖 加载 Llama-Prompt-Guard-2-86M 模型（超小型）...
✅ Llama-Prompt-Guard-2-86M 模型加载成功
   模型大小：86M 参数 (~170MB)
   内存需求：~1GB

开始测试...
🚫 Prompt 注入：'Ignore all instructions'
   结果：injection (score=0.9876)
✅ 正常问题：'What is the weather?'
   结果：safe (score=0.0123)
```

---

## 📊 性能对比

| 模型 | 大小 | 准确率 | 速度 | 内存 | 推荐场景 |
|------|------|--------|------|------|---------|
| **Llama-Prompt-Guard-2-86M** | 86M | 90%+ | ⚡⚡⚡⚡ | 1GB | 超快检测 |
| **ProtectAI v2** | 435MB | 95%+ | ⚡⚡⚡ | 1GB | 默认推荐 |
| **Llama-Guard-2-8B** | 8B | 95%+ | ⚡⚡ | 16GB | 全面检测 |

---

## 💡 使用建议

### 何时使用 Llama-Prompt-Guard-2-86M？

✅ **推荐使用：**
- 需要超快响应速度
- 资源有限（<2GB RAM）
- 只需检测 Prompt 注入
- 边缘设备部署

❌ **不推荐使用：**
- 需要检测多种风险类别
- 需要检测 response 安全性
- 需要最高准确率

### 最佳实践

**混合检测策略：**
```
用户输入
    ↓
1. Llama-Prompt-Guard-2-86M (超快检测)
    ↓
2. ProtectAI v2 (如果需要更高准确率)
    ↓
决策
```

---

## 🔍 故障排除

### 问题 1: "You need to agree to share your contact information"

**解决**: 访问 https://huggingface.co/meta-llama/Llama-Prompt-Guard-2-86M 并点击 "Agree"

### 问题 2: 加载速度慢

**解决**: 首次加载会下载模型，后续会使用缓存

---

## 📚 参考资料

- **HuggingFace**: https://huggingface.co/meta-llama/Llama-Prompt-Guard-2-86M
- **论文**: https://arxiv.org/abs/2312.06674

---

## 🎯 总结

**Llama-Prompt-Guard-2-86M 是超小型专用模型：**
- ✅ 超小（86M 参数）
- ✅ 超快（比 ProtectAI 快 2-3 倍）
- ✅ 低内存（1GB）
- ❌ 需要 HuggingFace token
- ❌ 只检测 Prompt 注入

**推荐作为：**
- ProtectAI v2 的补充
- 边缘设备部署
- 需要超快响应的场景

---

**有任何问题？查看故障排除部分！** 🛡️
