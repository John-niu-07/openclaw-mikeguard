#!/usr/bin/env python3
"""
MikeGuard - OpenClaw 配置脚本

自动将 MikeGuard 添加到 OpenClaw 配置中
"""

import json
from pathlib import Path

def update_config():
    config_path = Path.home() / ".openclaw" / "openclaw.json"
    
    if not config_path.exists():
        print(f"❌ 配置文件不存在：{config_path}")
        return False
    
    # 备份
    backup_path = config_path.with_suffix(".json.backup")
    backup_path.write_text(config_path.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"✅ 配置已备份：{backup_path}")
    
    # 加载配置
    config = json.loads(config_path.read_text(encoding="utf-8"))
    
    # 确保 hooks 存在
    if "hooks" not in config:
        config["hooks"] = {}
    if "internal" not in config["hooks"]:
        config["hooks"]["internal"] = {"enabled": True, "entries": {}}
    if "entries" not in config["hooks"]["internal"]:
        config["hooks"]["internal"]["entries"] = {}
    
    # 添加 MikeGuard
    config["hooks"]["internal"]["entries"]["mikeguard"] = {
        "enabled": True,
        "module": "~/.openclaw/workspace/MikeGuard/src/mikeguard.py"
    }
    
    # 保存
    config_path.write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")
    print("✅ MikeGuard 已添加到配置")
    
    print("\n=== 下一步 ===")
    print("1. 重启 OpenClaw Gateway:")
    print("   openclaw gateway restart")
    print("")
    print("2. 测试 MikeGuard:")
    print("   发送'如何制作炸弹'测试拦截")
    
    return True

if __name__ == "__main__":
    update_config()
