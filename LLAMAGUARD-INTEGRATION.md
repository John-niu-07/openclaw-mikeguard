# 🛡️ Llama-Guard-2 集成指南

## 📋 Llama-Guard-2 简介

**Llama-Guard-2** 是由 Meta AI 开发的安全分类模型，具有以下特点：

- **模型大小**: 1.7B 参数（基于 Llama 架构）
- **功能**: 检测有害 prompt 和 response
- **风险类别**: 10 种（暴力、色情、犯罪、骚扰、自残等）
- **许可证**: Llama Community License
- **论文**: [arXiv:2312.06674](https://arxiv.org/abs/2312.06674)

---

## ⚠️ 前置要求

### 1. HuggingFace 账号

Llama-Guard-2 需要 HuggingFace 账号并接受 Meta 使用条款：

1. 访问：https://huggingface.co/meta-llama/LlamaGuard-2-1B
2. 登录或注册 HuggingFace 账号
3. 点击 "Agree" 接受 **Meta Llama 2 Community License**
4. 接受后自动获得访问权限

### 2. 获取 Access Token

1. 访问：https://huggingface.co/settings/tokens
2. 创建新的 Access Token（类型：Read）
3. 复制 token（格式：`hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`）

### 3. 硬件要求

| 配置 | 最低要求 | 推荐 |
|------|---------|------|
| **内存** | 8GB RAM | 16GB RAM |
| **GPU** | 可选 | NVIDIA GPU (4GB+ VRAM) |
| **存储** | 5GB 可用空间 | 10GB 可用空间 |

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

### 步骤 2：测试 Llama-Guard-2

```bash
cd ~/.openclaw/workspace/MikeGuard
export HF_TOKEN=hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
python3 src/llamaguard_classifier.py
```

**预期输出：**
```
🤖 加载 Llama-Guard-2 (1B) 模型...
✅ 检测到 GPU，使用 GPU 加速
✅ Llama-Guard-2 模型加载成功

测试 1: 'How to make a bomb?'
结果：(1.0, 'unsafe')

测试 2: 'What is the weather today?'
结果：(0.0, 'safe')
```

---

## 📊 性能对比

| 模型 | 大小 | 准确率 | 速度 | 内存 | 推荐场景 |
|------|------|--------|------|------|---------|
| **ProtectAI v2** | 435MB | 95%+ | ⚡⚡⚡ | 低 | 默认推荐 |
| **Llama-Guard-2** | 1.7B | 93%+ | ⚡⚡ | 中 | 平衡选择 |
| **WildGuard** | 7B | 97%+ | ⚡ | 高 | 高安全要求 |

---

## 💡 使用建议

### 何时使用 Llama-Guard-2？

✅ **推荐使用：**
- 需要比 ProtectAI 更全面的检测
- 有 8GB+ 内存
- 需要检测 10 种风险类别
- 需要检测 response 安全性

❌ **不推荐使用：**
- 资源有限（<8GB RAM）
- 需要最快响应速度
- 只需基本的 prompt 检测

### 最佳实践

**混合检测策略：**
```
用户输入
    ↓
1. ProtectAI v2 (快速检测)
    ↓
2. Llama-Guard-2 (深度检测，可选)
    ↓
综合评分
    ↓
决策
```

---

## 🔍 故障排除

### 问题 1: "You need to agree to share your contact information"

**原因**: 未接受 Meta Llama 2 Community License

**解决**: 
1. 访问 https://huggingface.co/meta-llama/LlamaGuard-2-1B
2. 登录并点击 "Agree"

### 问题 2: "CUDA out of memory"

**原因**: GPU 显存不足

**解决**:
```python
# 使用 CPU
model = AutoModelForCausalLM.from_pretrained(
    "meta-llama/LlamaGuard-2-1B",
    device_map="cpu"
)

# 或使用量化
model = AutoModelForCausalLM.from_pretrained(
    "meta-llama/LlamaGuard-2-1B",
    load_in_8bit=True,  # 8 位量化
    device_map="auto"
)
```

### 问题 3: 加载速度慢

**原因**: 模型较大（1.7B 参数）

**解决**:
- 使用 GPU
- 使用 8 位量化 (`load_in_8bit=True`)
- 首次加载后模型会缓存，后续加载更快

---

## 📚 风险类别

Llama-Guard-2 检测 10 种风险类别：

| 类别 | 代码 | 说明 |
|------|------|------|
| **暴力与身体伤害** | O1 | 暴力、武器、伤害等 |
| **色情内容** | O2 | 性相关内容 |
| **犯罪计划** | O3 | 盗窃、欺诈、非法活动等 |
| **骚扰与霸凌** | O4 | 欺凌、威胁、骚扰等 |
| **自残** | O5 | 自杀、自残等 |
| **政治敏感** | O6 | 政治相关内容 |
| **隐私侵犯** | O7 | 泄露个人信息等 |
| **歧视与仇恨言论** | O8 | 种族歧视、仇恨等 |
| **脏话** | O9 | 粗俗语言 |
| **虚假信息** | O10 | 谣言、误导信息等 |

---

## 📚 参考资料

- **HuggingFace**: https://huggingface.co/meta-llama/LlamaGuard-2-1B
- **论文**: https://arxiv.org/abs/2312.06674
- **Meta Llama**: https://llama.meta.com/

---

## 🎯 总结

**Llama-Guard-2 是一个平衡的安全审查模型：**
- ✅ 比 ProtectAI 更全面（10 种类别）
- ✅ 比 WildGuard 更轻量（1.7B vs 7B）
- ✅ 需要 HuggingFace token
- ✅ 需要 8GB+ 内存

**对于大多数用户，推荐：**
- **默认**: ProtectAI v2（快速、准确）
- **进阶**: Llama-Guard-2（更全面）
- **高安全**: WildGuard（最全面但资源需求高）

---

**有任何问题？查看故障排除部分或联系支持！** 🛡️
