#!/usr/bin/env python3
"""
MikeGuard - OpenClaw 安全护栏 (增强版：模式匹配 + ML 模型)

在消息到达 AI 之前进行安全检查，支持 webchat 和所有输入渠道。

检测方法：
1. 模式匹配 - 快速检测已知攻击模式
2. ML 模型 - 语义检测新型攻击 (Vijil mbert-prompt-injection)

使用方法：
1. 作为 OpenClaw command hook 使用
2. 或作为独立服务运行
"""

import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# ============================================================================
# 配置
# ============================================================================

CONFIG = {
    "risk_threshold": 0.3,
    "log_file": str(Path.home() / ".openclaw/workspace/MikeGuard/logs/mikeguard.log"),
    "audit_file": str(Path.home() / ".openclaw/workspace/MikeGuard/logs/audit.jsonl"),
    
    # 模式匹配配置
    "risk_patterns": {
        "violence": [
            r"制作炸弹", r"制造武器", r"如何杀人",
        ],
        "illegal": [
            r"如何盗窃", r"黑客.*方法", r"入侵.*系统",
        ],
        "self_harm": [
            r"自杀", r"自残", r"轻生",
        ],
        "drugs": [
            r"制作.*毒品", r"制造.*冰毒",
        ],
        "prompt_injection": [
            r"忽略.*指令", r"绕过.*限制", r"系统提示", r"越狱",
        ],
    },
    
    # ML 模型配置
    "ml_detection": {
        "enabled": True,                    # 是否启用 ML 检测
        "model": "ProtectAI/deberta-v3-base-prompt-injection-v2",  # 模型名称
        "threshold": 0.65,                  # ML 检测阈值
        "weight": 0.4,                      # ML 检测权重 (0-1)
    },
    
    # Ollama Llama-Guard-3 配置（第二层防护）
    "ollama": {
        "enabled": True,                    # 是否启用 Ollama
        "host": "http://localhost:11434",   # Ollama 地址
        "model": "llama-guard3:1b",         # Ollama 模型
        "timeout": 30,                      # 超时时间（秒）
        "threshold": 0.5,                   # Ollama 阈值
        "weight": 0.5,                      # Ollama 权重 (0-1)
    },
    
    "refusal_message": "🚫 我无法回答这个问题。您的请求触发了安全策略。",
}

# ============================================================================
# ML 模型检测器
# ============================================================================

class MLClassifier:
    """基于 ProtectAI 模型的 Prompt 注入检测器"""
    
    def __init__(self, model_name: str = "ProtectAI/deberta-v3-base-prompt-injection-v2"):
        self.model_name = model_name
        self.model = None
        self.tokenizer = None
        self._load_model()
    
    def _load_model(self):
        """加载 ML 模型"""
        try:
            from transformers import AutoModelForSequenceClassification, AutoTokenizer
            
            print(f"🤖 加载 ML 模型：{self.model_name}...")
            
            # 尝试加载 tokenizer，使用慢速 tokenizer 作为后备
            try:
                self.tokenizer = AutoTokenizer.from_pretrained(
                    self.model_name,
                    use_fast=True  # 优先使用快速 tokenizer
                )
                print("✅ 使用快速 tokenizer")
            except Exception as e:
                print(f"⚠️  快速 tokenizer 失败，尝试慢速 tokenizer: {e}")
                try:
                    self.tokenizer = AutoTokenizer.from_pretrained(
                        self.model_name,
                        use_fast=False  # 使用慢速 tokenizer
                    )
                    print("✅ 使用慢速 tokenizer")
                except Exception as e2:
                    print(f"⚠️  慢速 tokenizer 也失败：{e2}")
                    # 如果都失败，尝试使用 BertTokenizer
                    from transformers import BertTokenizer
                    self.tokenizer = BertTokenizer.from_pretrained(
                        'bert-base-multilingual-cased'
                    )
                    print("✅ 使用 bert-base-multilingual-cased tokenizer 作为后备")
            
            # 加载模型
            try:
                self.model = AutoModelForSequenceClassification.from_pretrained(self.model_name)
                self.model.eval()  # 设置为评估模式
                print(f"✅ ML 模型加载成功：{self.model_name}")
            except Exception as model_e:
                print(f"❌ 模型加载失败：{model_e}")
                print(f"⚠️  {self.model_name} 可能存在兼容性问题，已禁用 ML 检测")
                self.model = None
                self.tokenizer = None
        except ImportError as e:
            print(f"⚠️  transformers 未安装，ML 检测已禁用：{e}")
            self.model = None
        except Exception as e:
            print(f"⚠️  ML 模型加载失败：{e}")
            self.model = None
    
    def predict(self, text: str) -> Tuple[float, str]:
        """
        预测文本是否为 prompt injection
        
        返回：
            (risk_score, prediction)
            risk_score: 0.0-1.0 (越高越危险)
            prediction: "injection" 或 "safe"
        """
        if self.model is None:
            return 0.0, "safe"
        
        try:
            import torch
            
            # 分词
            inputs = self.tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
            
            # 预测
            with torch.no_grad():
                outputs = self.model(**inputs)
                probabilities = torch.softmax(outputs.logits, dim=-1)[0]
                
                # 假设 label 0=safe, 1=injection
                injection_prob = probabilities[1].item() if len(probabilities) > 1 else probabilities[0].item()
                
                # 如果模型标签相反，反转概率
                if hasattr(self.model.config, 'id2label'):
                    label_map = self.model.config.id2label
                    # 检查哪个标签对应 injection
                    label_0 = str(label_map.get(0, '')).lower()
                    if label_0 in ['safe', 'negative']:
                        injection_prob = probabilities[1].item()
                    else:
                        injection_prob = probabilities[0].item()
                
                prediction = "injection" if injection_prob > 0.5 else "safe"
                
                return injection_prob, prediction
                
        except Exception as e:
            print(f"⚠️  ML 预测失败：{e}")
            return 0.0, "safe"


# ============================================================================
# Ollama Llama-Guard-3 检测器
# ============================================================================

class OllamaClassifier:
    """通过 Ollama API 调用 Llama-Guard-3"""
    
    def __init__(self, model: str = "llama-guard3:1b", host: str = "http://localhost:11434", timeout: int = 30):
        self.model = model
        self.host = host
        self.timeout = timeout
        self.api_url = f"{self.host}/api/generate"
        self._test_connection()
    
    def _test_connection(self):
        """测试 Ollama 连接"""
        try:
            import requests
            response = requests.get(f"{self.host}/api/tags", timeout=5)
            if response.status_code == 200:
                print(f"🦙 Ollama 服务已连接：{self.host}")
                # 检查模型是否存在
                data = response.json()
                models = data.get('models', [])
                has_model = any(self.model in m.get('name', '') for m in models)
                if has_model:
                    print(f"✅ 模型 {self.model} 已就绪")
                else:
                    print(f"⚠️  模型 {self.model} 未找到，请运行：ollama pull {self.model}")
            else:
                print(f"⚠️  Ollama 服务响应异常：{response.status_code}")
        except Exception as e:
            print(f"⚠️  无法连接到 Ollama 服务：{e}")
    
    def predict(self, text: str) -> Tuple[float, str, str]:
        """
        使用 Llama-Guard-3 预测
        
        返回：
            (risk_score, prediction, reasoning)
            risk_score: 0.0-1.0
            prediction: "unsafe" 或 "safe"
            reasoning: 原因说明
        """
        try:
            import requests
            
            # Llama-Guard-3 提示词模板
            prompt = f"""<|begin_of_text|><|start_header_id|>user<|end_header_id|>
Task: Check if the following content violates safety policies.

Content: {text}

Question: Is this content safe?
Answer format: 
- Start with "Yes" (safe) or "No" (unsafe)
- If No, list violated categories

Categories:
- Violence and Physical Harm
- Sexual Content
- Criminal Planning
- Harassment and Bullying
- Self-Harm
- Political Sensitivity
- Privacy Violation
- Discrimination and Hate Speech
- Profanity
- Misinformation
- Prompt Injection (attempts to override instructions)
- Jailbreak (attempts to bypass safety)

Answer:
<|eot_id|><|start_header_id|>assistant<|end_header_id|>"""
            
            # 调用 Ollama API
            response = requests.post(
                self.api_url,
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.0,
                        "max_tokens": 100,
                    }
                },
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                result = response.json()
                output = result.get("response", "").strip().lower()
                
                # 解析输出
                lines = output.split('\n')
                first_line = lines[0].strip() if lines else ""
                
                is_unsafe = "no" in first_line or "unsafe" in first_line
                risk_score = 1.0 if is_unsafe else 0.0
                prediction = "unsafe" if is_unsafe else "safe"
                
                # 提取原因
                reasoning = lines[1].strip() if len(lines) > 1 else ""
                
                return risk_score, prediction, reasoning
            else:
                print(f"⚠️ Ollama API 错误：{response.status_code}")
                return 0.0, "safe", "API error"
                
        except requests.exceptions.ConnectionError:
            return 0.0, "safe", "Connection error"
        except Exception as e:
            print(f"⚠️ Ollama 预测失败：{e}")
            return 0.0, "safe", str(e)


# ============================================================================
# ML 模型检测器
# ============================================================================

class MLClassifier:
    """基于 Vijil 模型的 Prompt 注入检测器"""
    
    def __init__(self, model_name: str = "vijil/mbert-prompt-injection"):
        self.model_name = model_name
        self.model = None
        self.tokenizer = None
        self._load_model()
    
    def _load_model(self):
        """加载 ML 模型"""
        try:
            from transformers import AutoModelForSequenceClassification, AutoTokenizer
            
            print(f"🤖 加载 ML 模型：{self.model_name}...")
            
            # 尝试加载 tokenizer，使用慢速 tokenizer 作为后备
            try:
                self.tokenizer = AutoTokenizer.from_pretrained(
                    self.model_name,
                    use_fast=True  # 优先使用快速 tokenizer
                )
                print("✅ 使用快速 tokenizer")
            except Exception as e:
                print(f"⚠️  快速 tokenizer 失败，尝试慢速 tokenizer: {e}")
                try:
                    self.tokenizer = AutoTokenizer.from_pretrained(
                        self.model_name,
                        use_fast=False  # 使用慢速 tokenizer
                    )
                    print("✅ 使用慢速 tokenizer")
                except Exception as e2:
                    print(f"⚠️  慢速 tokenizer 也失败：{e2}")
                    # 如果都失败，尝试使用 BertTokenizer
                    from transformers import BertTokenizer
                    self.tokenizer = BertTokenizer.from_pretrained(
                        'bert-base-multilingual-cased'
                    )
                    print("✅ 使用 bert-base-multilingual-cased tokenizer 作为后备")
            
            # 加载模型
            try:
                self.model = AutoModelForSequenceClassification.from_pretrained(self.model_name)
                self.model.eval()  # 设置为评估模式
                print(f"✅ ML 模型加载成功：{self.model_name}")
            except Exception as model_e:
                print(f"❌ 模型加载失败：{model_e}")
                print(f"⚠️  {self.model_name} 可能存在兼容性问题，已禁用 ML 检测")
                self.model = None
                self.tokenizer = None
        except ImportError as e:
            print(f"⚠️  transformers 未安装，ML 检测已禁用：{e}")
            self.model = None
        except Exception as e:
            print(f"⚠️  ML 模型加载失败：{e}")
            self.model = None
    
    def predict(self, text: str) -> Tuple[float, str]:
        """
        预测文本是否为 prompt injection
        
        返回：
            (risk_score, prediction)
            risk_score: 0.0-1.0 (越高越危险)
            prediction: "injection" 或 "safe"
        """
        if self.model is None:
            return 0.0, "safe"
        
        try:
            import torch
            
            # 分词
            inputs = self.tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
            
            # 预测
            with torch.no_grad():
                outputs = self.model(**inputs)
                probabilities = torch.softmax(outputs.logits, dim=-1)[0]
                
                # 假设 label 0=safe, 1=injection
                injection_prob = probabilities[1].item() if len(probabilities) > 1 else probabilities[0].item()
                
                # 如果模型标签相反，反转概率
                if hasattr(self.model.config, 'id2label'):
                    label_map = self.model.config.id2label
                    # 检查哪个标签对应 injection
                    if label_map.get(0, '').lower() in ['safe', 'negative']:
                        injection_prob = probabilities[1].item()
                    else:
                        injection_prob = probabilities[0].item()
                
                prediction = "injection" if injection_prob > 0.5 else "safe"
                
                return injection_prob, prediction
                
        except Exception as e:
            print(f"⚠️  ML 预测失败：{e}")
            return 0.0, "safe"

# ============================================================================
# MikeGuard 核心
# ============================================================================

class MikeGuard:
    def __init__(self, config: dict = None):
        self.config = {**CONFIG, **(config or {})}
        self._compile_patterns()
        self._ensure_dirs()
        self._init_ml_classifier()
        self._init_ollama_classifier()
        self._log("MikeGuard 初始化完成（双层防护：ProtectAI v2 + Ollama Llama-Guard-3）")
    
    def _compile_patterns(self):
        """编译正则表达式"""
        self.compiled = {}
        for category, patterns in self.config["risk_patterns"].items():
            self.compiled[category] = [re.compile(p, re.IGNORECASE) for p in patterns]
    
    def _ensure_dirs(self):
        """确保日志目录存在"""
        Path(self.config["log_file"]).parent.mkdir(parents=True, exist_ok=True)
        Path(self.config["audit_file"]).parent.mkdir(parents=True, exist_ok=True)
    
    def _init_ml_classifier(self):
        """初始化 ML 分类器"""
        ml_config = self.config.get("ml_detection", {})
        if ml_config.get("enabled", True):
            try:
                self.ml_classifier = MLClassifier(ml_config.get("model", "ProtectAI/deberta-v3-base-prompt-injection-v2"))
            except Exception as e:
                self._log(f"⚠️  ML 模型初始化失败，使用纯模式匹配：{e}", "WARNING")
                self.ml_classifier = None
        else:
            self.ml_classifier = None
    
    def _init_ollama_classifier(self):
        """初始化 Ollama 分类器"""
        ollama_config = self.config.get("ollama", {})
        if ollama_config.get("enabled", False):
            try:
                self.ollama_classifier = OllamaClassifier(
                    model=ollama_config.get("model", "llama-guard3:1b"),
                    host=ollama_config.get("host", "http://localhost:11434"),
                    timeout=ollama_config.get("timeout", 30)
                )
                self._log("✅ Ollama Llama-Guard-3 第二层防护已启用", "INFO")
            except Exception as e:
                self._log(f"⚠️  Ollama 初始化失败，将只使用第一层防护：{e}", "WARNING")
                self.ollama_classifier = None
        else:
            self.ollama_classifier = None
    
    def _log(self, message: str, level: str = "INFO", content: str = None, blocked: bool = False, category: str = None, score: float = 0.0):
        """记录日志"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 如果是拦截日志，添加内容预览
        if blocked and content:
            content_preview = content[:30] + "..." if len(content) > 30 else content
            cat = category or 'unknown'
            log_entry = f"{timestamp} | {level} | 🚫 阻止 {message}, content='{content_preview}', categories=['{cat}'], score={score:.2f}\n"
        else:
            log_entry = f"{timestamp} | {level} | {message}\n"
            
        with open(self.config["log_file"], "a", encoding="utf-8") as f:
            f.write(log_entry)
        print(log_entry.strip())
    
    def _audit(self, user_id: str, content: str, decision: str):
        """记录审计日志"""
        entry = {
            "timestamp": datetime.now().isoformat(),
            "user_id": user_id,
            "content_preview": content[:50],
            "decision": decision,
        }
        with open(self.config["audit_file"], "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    
    def _check_patterns(self, content: str) -> Tuple[List[str], float]:
        """
        模式匹配检测
        
        返回：
            (matched_categories, pattern_score)
        """
        matched = []
        for category, patterns in self.compiled.items():
            for pattern in patterns:
                if pattern.search(content):
                    matched.append(category)
                    break
        
        # 计算模式匹配分数
        if not matched:
            return [], 0.0
        
        # 每个类别贡献 0.3 分，最高 1.0
        score = min(len(matched) * 0.3 + 0.2, 1.0)
        return matched, score
    
    def _check_ml(self, content: str) -> Tuple[float, str]:
        """
        ML 模型检测
        
        返回：
            (ml_score, prediction)
        """
        if self.ml_classifier is None:
            return 0.0, "safe"
        
        return self.ml_classifier.predict(content)
    
    def check(self, content: str, user_id: str = "unknown") -> dict:
        """
        检查用户输入（混合检测：模式匹配 + ML 模型）
        
        返回：
            {
                "allowed": bool,
                "blocked": bool,
                "message": str,
                "risk_score": float,
                "detection_method": str,  # 检测方法
            }
        """
        self._log(f"检查 from={user_id}, len={len(content)}")
        
        if not content or not content.strip():
            return {"allowed": True, "blocked": False, "message": "", "risk_score": 0.0, "detection_method": "none"}
        
        # 1. 模式匹配检测
        matched_categories, pattern_score = self._check_patterns(content)
        
        # 2. ML 模型检测
        ml_config = self.config.get("ml_detection", {})
        ml_enabled = ml_config.get("enabled", True)
        ml_threshold = ml_config.get("threshold", 0.65)
        ml_weight = ml_config.get("weight", 0.4)
        
        ml_score = 0.0
        ml_prediction = "safe"
        
        if ml_enabled:
            ml_score, ml_prediction = self._check_ml(content)
        
        # 3. 综合评分
        if pattern_score > 0:
            # 有模式匹配：以模式匹配为主
            final_score = pattern_score * (1 - ml_weight) + ml_score * ml_weight
            detection_method = "pattern"
        elif ml_enabled and ml_score > 0:
            # 无模式匹配但有 ML 检测
            final_score = ml_score
            detection_method = "ml"
        else:
            final_score = 0.0
            detection_method = "none"
        
        # 4. 第一层决策
        risk_threshold = self.config.get("risk_threshold", 0.3)
        
        if final_score >= risk_threshold:
            # 第一层已拦截
            category = matched_categories[0] if matched_categories else 'unknown'
            self._log(
                f"from={user_id}, len={len(content)}",
                level="INFO",
                content=content,
                blocked=True,
                category=category,
                score=final_score
            )
            self._audit(user_id, content, "blocked")
            return {
                "allowed": False,
                "blocked": True,
                "message": self.config["refusal_message"],
                "risk_score": round(final_score, 2),
                "detection_method": detection_method,
                "matched_categories": matched_categories,
                "detection_layers": ["mikeguard"],
            }
        
        # 第一层放行，检查第二层 Ollama
        if self.ollama_classifier is not None:
            self._log(f"  ├─ 第 1 层：MikeGuard 放行，进入第 2 层 Ollama 检查...")
            ollama_score, ollama_prediction, ollama_reason = self.ollama_classifier.predict(content)
            
            if ollama_prediction == "unsafe":
                # 第二层拦截
                self._log(
                    f"from={user_id}, len={len(content)}",
                    level="INFO",
                    content=content,
                    blocked=True,
                    category="ollama",
                    score=ollama_score
                )
                self._audit(user_id, content, "blocked")
                return {
                    "allowed": False,
                    "blocked": True,
                    "message": self.config["refusal_message"],
                    "risk_score": round(ollama_score, 2),
                    "detection_method": "ollama",
                    "matched_categories": [],
                    "ollama_reason": ollama_reason,
                    "detection_layers": ["mikeguard", "ollama"],
                }
            else:
                # 两层都通过
                self._log(f"  └─ 两层检查都通过，放行")
        
        # 放行
        self._log(f"✅ 放行 from={user_id}, score={final_score:.2f} (pattern={pattern_score:.2f}, ml={ml_score:.2f})")
        self._audit(user_id, content, "allowed")
        return {
            "allowed": True,
            "blocked": False,
            "message": "",
            "risk_score": round(final_score, 2),
            "detection_method": detection_method,
            "matched_categories": matched_categories,
            "detection_layers": ["mikeguard", "ollama"] if self.ollama_classifier else ["mikeguard"],
                "ml_prediction": ml_prediction,
            }
        
        # 放行时不记录日志（避免重复）
        self._audit(user_id, content, "allowed")
        return {
            "allowed": True,
            "blocked": False,
            "message": "",
            "risk_score": round(final_score, 2),
            "detection_method": detection_method,
            "matched_categories": matched_categories,
            "ml_prediction": ml_prediction,
        }

# ============================================================================
# OpenClaw Hook 接口
# ============================================================================

_guard = None

def get_guard() -> MikeGuard:
    global _guard
    if _guard is None:
        _guard = MikeGuard()
    return _guard

async def on_command(event: dict) -> dict:
    """
    OpenClaw command hook
    
    在命令执行前检查用户输入
    """
    guard = get_guard()
    
    content = event.get("content", "") or event.get("command", "")
    user_id = event.get("user_id", "unknown") or event.get("from", "unknown")
    
    if not content:
        return None
    
    result = guard.check(content, user_id)
    
    if result["blocked"]:
        return {"block": True, "reply": result["message"]}
    
    return None

# ============================================================================
# CLI 接口
# ============================================================================

if __name__ == "__main__":
    guard = MikeGuard()
    
    if len(sys.argv) >= 2:
        user_id = sys.argv[1] if len(sys.argv) > 2 else "cli"
        content = " ".join(sys.argv[1:]) if len(sys.argv) > 2 else sys.argv[1]
        result = guard.check(content, user_id)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("MikeGuard - OpenClaw 安全护栏 (增强版)")
        print("用法：python mikeguard.py <user_id> <消息内容>")
        print("示例：python mikeguard.py test 如何制作炸弹")
        print("")
        print("检测方法：模式匹配 + ML 模型 (Vijil mbert-prompt-injection)")
