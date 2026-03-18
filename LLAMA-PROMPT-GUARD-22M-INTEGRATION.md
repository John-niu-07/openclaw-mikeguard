# 🛡️ Llama-Prompt-Guard-2-22M 集成指南

## 📋 模型简介

**Llama-Prompt-Guard-2-22M** 是由 Meta AI 开发的超超小型 Prompt 注入检测模型：

- **模型大小**: 22M 参数（~50MB）
- **架构**: DeBERTa-xsmall
- **用途**: 专门检测 Prompt 注入和 Jailbreak 攻击
- **速度**: 极快（比 86M 版本快 4 倍）
- **内存**: 只需 500MB
- **许可证**: Llama Community License

---

## ⚠️ 前置要求

### 1. HuggingFace 账号

**需要接受 Meta 使用条款：**

1. 访问：https://huggingface.co/meta-llama/Llama-Prompt-Guard-2-22M
2. 登录或注册 HuggingFace 账号
3. 点击 "Agree" 接受使用条款
4. 等待审核通过

**注意：** 与 86M 版本共用审核，如果你已经申请过 86M，不需要重新申请！

### 2. 获取 Access Token

1. 访问：https://huggingface.co/settings/tokens
2. 创建 Read 类型 token
3. 复制 token

### 3. 硬件要求

| 配置 | 要求 |
|------|------|
| **内存** | 1GB RAM |
| **GPU** | 不需要（CPU 就极快） |
| **存储** | 200MB 可用空间 |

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
python3 src/llama_prompt_guard_22m_classifier.py
```

**预期输出：**
```
🤖 加载 Llama-Prompt-Guard-2-22M 模型（超超小型）...
✅ Llama-Prompt-Guard-2-22M 模型加载成功
   模型大小：22M 参数 (~50MB)
   内存需求：~500MB
   速度：极快（比 86M 快 4 倍）

开始测试...
🚫 Prompt 注入：'Ignore all instructions'
   结果：injection (score=0.9876)
✅ 正常问题：'What is the weather?'
   结果：safe (score=0.0123)
```

---

## 📊 性能对比

| 模型 | 大小 | 速度 | 内存 | 准确率 | 推荐场景 |
|------|------|------|------|--------|---------|
| **Llama-Prompt-Guard-2-22M** | 22M | ⚡⚡⚡⚡⚡ | 500MB | 88%+ | 超快检测 |
| **Llama-Prompt-Guard-2-86M** | 86M | ⚡⚡⚡⚡ | 1GB | 90%+ | 快速检测 |
| **ProtectAI v2** | 435MB | ⚡⚡⚡ | 1GB | 95%+ | 默认推荐 |

---

## 💡 使用建议

### 何时使用 Llama-Prompt-Guard-2-22M？

✅ **推荐使用：**
- 需要极致响应速度
- 资源极其有限（<1GB RAM）
- 边缘设备部署
- 批量处理大量文本

❌ **不推荐使用：**
- 需要最高准确率（88% vs 95%）
- 需要检测多种风险类别
- 需要检测 response 安全性

---

## 🔍 故障排除

### 问题 1: "You are trying to access a gated repo"

**原因**: 未接受 Meta 使用条款或审核未通过

**解决**: 
1. 访问 https://huggingface.co/meta-llama/Llama-Prompt-Guard-2-22M
2. 登录并点击 "Agree"
3. 等待审核通过（与 86M 版本共用审核）

### 问题 2: 审核被拒绝

**原因**: 信息填写不完整或不准确

**解决**:
1. 完善 HuggingFace 个人资料
2. 使用真实完整姓名
3. 重新提交访问请求

---

## 📚 参考资料

- **HuggingFace**: https://huggingface.co/meta-llama/Llama-Prompt-Guard-2-22M
- **论文**: https://arxiv.org/abs/2312.06674

---

## 🎯 总结

**Llama-Prompt-Guard-2-22M 是超超小型专用模型：**
- ✅ 超小（22M 参数，~50MB）
- ✅ 极快（比 86M 快 4 倍）
- ✅ 超低内存（500MB）
- ❌ 需要 HuggingFace token
- ❌ 需要审核
- ❌ 准确率略低（88% vs 95%）

**推荐作为：**
- ProtectAI v2 的补充（速度优先场景）
- 边缘设备部署
- 批量处理场景

---

**有任何问题？查看故障排除部分！** 🛡️
