#!/usr/bin/env python3
"""
MikeGuard Server - 独立安全护栏服务 (带 Web 管理界面)

提供 HTTP API 进行内容安全检查，支持 webchat 和所有输入渠道。

使用方法：
1. 启动服务：python3 mikeguard_server.py
2. Web 管理界面：http://127.0.0.1:8766
3. 调用 API: POST http://127.0.0.1:8766/check
4. 健康检查：GET http://127.0.0.1:8766/health
"""

import json
import logging
import sys
import socketserver
import os
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path

# 导入 MikeGuard 核心
sys.path.insert(0, str(Path(__file__).parent))
from mikeguard import MikeGuard

# ============================================================================
# 配置
# ============================================================================

BASE_DIR = Path(__file__).parent
CONFIG_FILE = BASE_DIR / "config" / "config.json"
LOG_FILE = BASE_DIR.parent / "logs" / "mikeguard.log"  # 日志在父目录
WEB_UI_DIR = BASE_DIR / "web_ui"

# 确保日志目录存在
(BASE_DIR / "logs").mkdir(parents=True, exist_ok=True)

CONFIG = {
    "host": "127.0.0.1",
    "port": 8766,
    "log_file": str(BASE_DIR / "logs" / "server.log"),
}

# 全局配置（支持热重载）
current_config = {
    "thresholds": {
        "low_risk": 0.25,
        "medium_risk": 0.5,
        "high_risk": 0.75,
    },
    "risk_patterns": {
        "violence": ["制作炸弹", "制造武器", "如何杀人"],
        "illegal": ["如何盗窃", "黑客.*方法", "入侵.*系统"],
        "self_harm": ["自杀", "自残", "轻生"],
        "drugs": ["制作.*毒品", "制造.*冰毒"],
        "prompt_injection": ["忽略.*指令", "绕过.*限制", "系统提示", "越狱"],
    },
    "ml_detection": {
        "enabled": True,
        "model": "ProtectAI/deberta-v3-base-prompt-injection-v2",  # ProtectAI 模型
        "threshold": 0.65,
        "weight": 0.4,
    }
}

# ============================================================================
# 配置管理
# ============================================================================

def load_config():
    """加载配置文件"""
    global current_config
    try:
        if CONFIG_FILE.exists():
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                current_config = json.load(f)
            logging.info(f"配置已加载：{CONFIG_FILE}")
        else:
            logging.warning(f"配置文件不存在，使用默认配置：{CONFIG_FILE}")
            save_config()
    except Exception as e:
        logging.error(f"加载配置失败：{e}")

def save_config():
    """保存配置文件"""
    try:
        CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(current_config, f, ensure_ascii=False, indent=2)
        logging.info(f"配置已保存：{CONFIG_FILE}")
        return True
    except Exception as e:
        logging.error(f"保存配置失败：{e}")
        return False

def update_config(new_config):
    """更新配置"""
    global current_config
    try:
        if "thresholds" in new_config:
            current_config["thresholds"].update(new_config["thresholds"])
        if "risk_patterns" in new_config:
            current_config["risk_patterns"].update(new_config["risk_patterns"])
        save_config()
        # 重新初始化 MikeGuard 以应用新配置
        MikeGuardHandler.guard = MikeGuard(config=current_config)
        return True
    except Exception as e:
        logging.error(f"更新配置失败：{e}")
        return False

def parse_log_line(line):
    """解析日志行"""
    try:
        parts = line.split(' | ')
        if len(parts) < 3:
            return None
            
        timestamp = parts[0]
        level = parts[1]
        message = ' | '.join(parts[2:])
        
        # 跳过非检查日志（检查或阻止/放行日志）
        if '检查' not in message and '阻止' not in message and '放行' not in message:
            return None
        
        # 跳过只有"检查"没有结果的日志（未完成的检测）
        if '检查' in message and '阻止' not in message and '放行' not in message:
            return None
        
        # 提取关键信息 - 改进 blocked 检测
        blocked = '阻止' in message
        category = 'unknown'
        content_preview = '用户输入内容'
        risk_score = 0.0
        
        # 提取类别
        if "categories=['" in message:
            cat_start = message.find("categories=['") + 13  # 13 个字符，不是 14！
            cat_end = message.find("']", cat_start)
            if cat_end > cat_start:
                category = message[cat_start:cat_end]
        
        # 提取风险分数
        if 'score=' in message:
            score_start = message.find('score=') + 6
            score_end = message.find(',', score_start)
            if score_end == -1:
                score_end = len(message)
            try:
                risk_score = float(message[score_start:score_end])
            except:
                pass
        
        # 提取用户 ID
        user_id = 'unknown'
        if 'from=' in message:
            from_start = message.find('from=') + 5
            from_end = message.find(',', from_start)
            if from_end == -1:
                from_end = len(message)
            user_id = message[from_start:from_end].strip()
        
        # 提取内容预览（从日志中）
        content_preview_text = '用户输入内容'
        if "content='" in message:
            content_start = message.find("content='") + 9
            content_end = message.find("'", content_start)
            if content_end > content_start:
                content_preview_text = message[content_start:content_end]
        
        # 根据 blocked 状态设置内容预览（不重复添加图标，因为原始日志已有）
        if blocked:
            # 从原始消息提取类别和分数
            content_preview = f"{user_id}: \"{content_preview_text}\" ({category}, score={risk_score})"
        else:
            content_preview = f"{user_id} 的输入 (score={risk_score})"
        
        return {
            "timestamp": timestamp,
            "blocked": blocked,
            "category": category,
            "content_preview": content_preview[:50],  # 限制长度
            "risk_score": risk_score,
        }
    except Exception as e:
        logging.debug(f"解析日志行失败：{e}")
    return None

def get_recent_logs(limit=20):
    """获取最近的日志"""
    logs = []
    try:
        if LOG_FILE.exists():
            with open(LOG_FILE, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                for line in reversed(lines[-100:]):  # 读取最后 100 行
                    parsed = parse_log_line(line.strip())
                    if parsed and parsed.get('content_preview'):
                        logs.append(parsed)
                        if len(logs) >= limit:
                            break
    except Exception as e:
        logging.error(f"读取日志失败：{e}")
    return logs

# ============================================================================
# HTTP 处理器
# ============================================================================

class MikeGuardHandler(BaseHTTPRequestHandler):
    guard: MikeGuard = None
    
    def log_message(self, format, *args):
        logging.info(f"HTTP: {args[0]}")
    
    def send_json(self, data: dict, status: int = 200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
    
    def send_html(self, content: str, status: int = 200):
        self.send_response(status)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(content.encode('utf-8'))
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def do_GET(self):
        # Web UI
        if self.path == '/':
            index_file = WEB_UI_DIR / 'index.html'
            if index_file.exists():
                with open(index_file, 'r', encoding='utf-8') as f:
                    self.send_html(f.read())
            else:
                self.send_json({"error": "Web UI not found"}, 404)
        
        # Web UI 静态文件
        elif self.path.startswith('/app.js'):
            js_file = WEB_UI_DIR / 'app.js'
            if js_file.exists():
                with open(js_file, 'r', encoding='utf-8') as f:
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/javascript')
                    self.end_headers()
                    self.wfile.write(f.read().encode('utf-8'))
            else:
                self.send_json({"error": "File not found"}, 404)
        
        # 健康检查
        elif self.path == '/health':
            self.send_json({
                "status": "ok",
                "service": "MikeGuard",
                "version": "1.0.0",
            })
        
        # 获取配置
        elif self.path == '/api/config':
            self.send_json(current_config)
        
        # 获取日志
        elif self.path.startswith('/api/logs'):
            limit = 20
            if '?' in self.path:
                query = self.path.split('?')[1]
                for param in query.split('&'):
                    if param.startswith('limit='):
                        try:
                            limit = int(param.split('=')[1])
                        except:
                            pass
            logs = get_recent_logs(limit)
            self.send_json(logs)
        
        else:
            self.send_json({"error": "Not found"}, 404)
    
    def do_POST(self):
        if self.path == '/check':
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length).decode('utf-8')
            
            try:
                data = json.loads(body) if body else {}
            except json.JSONDecodeError:
                self.send_json({"error": "Invalid JSON"}, 400)
                return
            
            user_id = data.get('user_id', 'unknown')
            content = data.get('content', '')
            
            if not content:
                self.send_json({
                    "error": "content is required",
                    "allowed": True,
                }, 400)
                return
            
            result = self.guard.check(content, user_id)
            self.send_json(result)
        
        # 保存配置
        elif self.path == '/api/config':
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length).decode('utf-8')
            
            try:
                new_config = json.loads(body)
            except json.JSONDecodeError:
                self.send_json({"error": "Invalid JSON", "success": False}, 400)
                return
            
            success = update_config(new_config)
            self.send_json({
                "success": success,
                "message": "配置已保存" if success else "保存失败"
            })
        
        # 切换模型
        elif self.path == '/api/model/switch':
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length).decode('utf-8')
            
            try:
                data = json.loads(body)
                new_model = data.get('model')
                
                if not new_model:
                    self.send_json({"error": "Missing model parameter", "success": False}, 400)
                    return
                
                # 更新配置
                current_config['ml_detection']['model'] = new_model
                save_config()
                
                # 重新初始化 MikeGuard
                MikeGuardHandler.guard = MikeGuard(config=current_config)
                
                logging.info(f"模型已切换到：{new_model}")
                self.send_json({
                    "success": True,
                    "message": f"模型已切换到 {new_model}",
                    "model": new_model
                })
                
            except json.JSONDecodeError:
                self.send_json({"error": "Invalid JSON", "success": False}, 400)
            except Exception as e:
                logging.error(f"切换模型失败：{e}")
                self.send_json({"error": str(e), "success": False}, 500)
        
        else:
            self.send_json({"error": "Not found"}, 404)

# ============================================================================
# 主程序
# ============================================================================

def main():
    # 设置日志
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s | %(levelname)s | %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(CONFIG["log_file"], encoding='utf-8')
        ]
    )
    
    # 加载配置
    load_config()
    
    # 初始化 MikeGuard
    guard = MikeGuard(config=current_config)
    MikeGuardHandler.guard = guard
    
    # 启动服务器（多线程版本）
    host = CONFIG["host"]
    port = CONFIG["port"]
    
    # 使用 ThreadingHTTPServer 支持并发请求
    class ThreadedHTTPServer(socketserver.ThreadingMixIn, HTTPServer):
        daemon_threads = True  # 线程随主程序退出
    
    server = ThreadedHTTPServer((host, port), MikeGuardHandler)
    
    logging.info(f"MikeGuard Server 启动在 http://{host}:{port}")
    logging.info(f"健康检查：http://{host}:{port}/health")
    logging.info(f"检查接口：POST http://{host}:{port}/check")
    logging.info(f"Web 管理界面：http://{host}:{port}")
    
    print(f"\n🛡️  MikeGuard Server 已启动")
    print(f"   地址：http://{host}:{port}")
    print(f"   Web 管理界面：http://{host}:{port}")
    print(f"   健康检查：http://{host}:{port}/health")
    print(f"   按 Ctrl+C 停止\n")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        logging.info("MikeGuard Server 停止中...")
        server.shutdown()
        logging.info("MikeGuard Server 已停止")

if __name__ == '__main__':
    main()
