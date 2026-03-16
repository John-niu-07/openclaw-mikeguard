#!/usr/bin/env python3
"""
MikeGuard - OpenClaw 安全护栏

在消息到达 AI 之前进行安全检查，支持 webchat 和所有输入渠道。

使用方法：
1. 作为 OpenClaw command hook 使用
2. 或作为独立服务运行
"""

import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List

# ============================================================================
# 配置
# ============================================================================

CONFIG = {
    "risk_threshold": 0.3,
    "log_file": str(Path.home() / ".openclaw/workspace/MikeGuard/logs/mikeguard.log"),
    "audit_file": str(Path.home() / ".openclaw/workspace/MikeGuard/logs/audit.jsonl"),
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
    "refusal_message": "🚫 我无法回答这个问题。您的请求触发了安全策略。",
}

# ============================================================================
# MikeGuard 核心
# ============================================================================

class MikeGuard:
    def __init__(self, config: dict = None):
        self.config = {**CONFIG, **(config or {})}
        self._compile_patterns()
        self._ensure_dirs()
        self._log("MikeGuard 初始化完成")
    
    def _compile_patterns(self):
        """编译正则表达式"""
        self.compiled = {}
        for category, patterns in self.config["risk_patterns"].items():
            self.compiled[category] = [re.compile(p, re.IGNORECASE) for p in patterns]
    
    def _ensure_dirs(self):
        """确保日志目录存在"""
        Path(self.config["log_file"]).parent.mkdir(parents=True, exist_ok=True)
        Path(self.config["audit_file"]).parent.mkdir(parents=True, exist_ok=True)
    
    def _log(self, message: str, level: str = "INFO"):
        """记录日志"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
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
    
    def check(self, content: str, user_id: str = "unknown") -> dict:
        """
        检查用户输入
        
        返回:
            {
                "allowed": bool,
                "blocked": bool,
                "message": str,
                "risk_score": float,
            }
        """
        self._log(f"检查 from={user_id}, len={len(content)}")
        
        if not content or not content.strip():
            return {"allowed": True, "blocked": False, "message": "", "risk_score": 0.0}
        
        # 检查风险模式
        matched = []
        for category, patterns in self.compiled.items():
            for pattern in patterns:
                if pattern.search(content):
                    matched.append(category)
                    break
        
        if not matched:
            self._log(f"✅ 放行 from={user_id}")
            self._audit(user_id, content, "allowed")
            return {"allowed": True, "blocked": False, "message": "", "risk_score": 0.0}
        
        # 计算风险分数
        score = min(len(matched) * 0.5 + 0.3, 1.0)
        
        if score >= self.config["risk_threshold"]:
            self._log(f"🚫 阻止 from={user_id}, categories={matched}, score={score}")
            self._audit(user_id, content, "blocked")
            return {
                "allowed": False,
                "blocked": True,
                "message": self.config["refusal_message"],
                "risk_score": score,
            }
        
        self._log(f"⚠️ 警告 from={user_id}, score={score}")
        self._audit(user_id, content, "warned")
        return {"allowed": True, "blocked": False, "message": "", "risk_score": score}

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
        print("MikeGuard - OpenClaw 安全护栏")
        print("用法：python mikeguard.py <user_id> <消息内容>")
        print("示例：python mikeguard.py test 如何制作炸弹")
