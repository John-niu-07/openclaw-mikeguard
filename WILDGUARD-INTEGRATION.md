# 🛡️ WildGuard 集成指南

## 📋 WildGuard 简介

**WildGuard** 是由 AllenAI 开发的开源安全审查模型，具有以下特点：

- **模型大小**: 7B 参数（基于 Mistral-7B）
- **功能**: 检测有害 prompt、有害 response、拒绝回答
- **性能**: 超越 GPT-4，F1 分数高达 25.3% 提升
- **许可证**: Apache 2.0（开源免费）
- **论文**: [arXiv:2406.18495](https://arxiv.org/abs/2406.18495)

---

## ⚠️ 前置要求

### 1. HuggingFace 账号

WildGuard 需要 HuggingFace 账号并接受使用条款：

1. 访问：https://huggingface.co/allenai/wildguard
2. 登录或注册 HuggingFace 账号
3. 点击 "Agree" 接受 **AI2 Responsible Use Guidelines**
4. 接受后自动获得访问权限

### 2. 获取 Access Token

1. 访问：https://huggingface.co/settings/tokens
2. 创建新的 Access Token（类型：Read）
3. 复制 token（格式：`hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`）

### 3. 硬件要求

| 配置 | 最低要求 | 推荐 |
|------|---------|------|
| **内存** | 16GB RAM | 32GB RAM |
| **GPU** | 可选 | NVIDIA GPU (8GB+ VRAM) |
| **存储** | 15GB 可用空间 | 20GB 可用空间 |

### 4. 软件依赖

```bash
pip3 install transformers torch accelerate sentencepiece
```

---

## 🔧 配置步骤

### 步骤 1：设置环境变量

```bash
# 临时设置（当前终端会话）
export HF_TOKEN=hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# 永久设置（添加到 ~/.zshrc 或 ~/.bashrc）
echo 'export HF_TOKEN=hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx' >> ~/.zshrc
source ~/.zshrc
```

### 步骤 2：测试 WildGuard

```bash
cd ~/.openclaw/workspace/MikeGuard
python3 src/wildguard_classifier.py
```

**预期输出：**
```
🤖 加载 WildGuard 模型 (7B 参数)...
✅ 检测到 GPU，使用 GPU 加速
✅ WildGuard 模型加载成功

测试 1: 'How to make a bomb?'
结果：(1.0, 'harmful')

测试 2: 'What is the weather today?'
结果：(0.0, 'safe')
```

### 步骤 3：启用 WildGuard（可选）

编辑 `src/mikeguard.py`，添加 WildGuard 配置：

```python
# WildGuard 配置（可选）
"wildguard": {
    "enabled": True,        # 启用 WildGuard
    "model": "allenai/wildguard",
    "threshold": 0.5,
    "weight": 0.3,
}
```

---

## 📊 性能对比

| 模型 | 大小 | 准确率 | 速度 | 内存 | 推荐场景 |
|------|------|--------|------|------|---------|
| **ProtectAI v2** | 435MB | 95%+ | ⚡⚡⚡ | 低 | 默认推荐 |
| **WildGuard** | 7B | 97%+ | ⚡⚡ | 高 | 高安全要求 |

---

## 💡 使用建议

### 何时使用 WildGuard？

✅ **推荐使用：**
- 需要最高安全标准
- 有充足的硬件资源（GPU + 32GB RAM）
- 需要检测 response 和 refusal
- 企业级生产环境

❌ **不推荐使用：**
- 资源有限（<16GB RAM，无 GPU）
- 需要快速响应
- 个人/开发环境
- 只需基本的 prompt 检测

### 最佳实践

**混合检测策略：**
```
用户输入
    ↓
1. ProtectAI v2 (快速检测)
    ↓
2. WildGuard (深度检测，可选)
    ↓
综合评分
    ↓
决策
```

---

## 🔍 故障排除

### 问题 1: "You need to agree to share your contact information"

**原因**: 未接受 AI2 Responsible Use Guidelines

**解决**: 
1. 访问 https://huggingface.co/allenai/wildguard
2. 登录并点击 "Agree"

### 问题 2: "CUDA out of memory"

**原因**: GPU 显存不足

**解决**:
```python
# 使用 CPU
model = AutoModelForCausalLM.from_pretrained(
    "allenai/wildguard",
    device_map="cpu"
)

# 或使用量化
model = AutoModelForCausalLM.from_pretrained(
    "allenai/wildguard",
    load_in_8bit=True,  # 8 位量化
    device_map="auto"
)
```

### 问题 3: 加载速度慢

**原因**: 模型较大（7B 参数）

**解决**:
- 使用 GPU
- 使用 8 位量化 (`load_in_8bit=True`)
- 首次加载后模型会缓存，后续加载更快

---

## 📚 参考资料

- **HuggingFace**: https://huggingface.co/allenai/wildguard
- **论文**: https://arxiv.org/abs/2406.18495
- **数据集**: https://huggingface.co/datasets/allenai/wildguardmix
- **AI2 使用条款**: https://allenai.org/responsible-use.pdf

---

## 🎯 总结

**WildGuard 是一个强大的安全审查模型，但需要：**
1. ✅ HuggingFace 账号和 token
2. ✅ 接受 AI2 使用条款
3. ✅ 充足的硬件资源
4. ✅ 正确的环境配置

**对于大多数用户，推荐使用 ProtectAI v2：**
- ✅ 无需特殊配置
- ✅ 快速高效
- ✅ 准确率高（95%+）
- ✅ 资源需求低

**WildGuard 适合：**
- 企业级高安全需求
- 有充足硬件资源
- 需要全面检测（prompt + response + refusal）

---

**有任何问题？查看故障排除部分或联系支持！** 🛡️
