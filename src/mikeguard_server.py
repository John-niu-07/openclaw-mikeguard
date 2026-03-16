#!/usr/bin/env python3
"""
MikeGuard Server - 独立安全护栏服务

提供 HTTP API 进行内容安全检查，支持 webchat 和所有输入渠道。

使用方法：
1. 启动服务：python3 mikeguard_server.py
2. 调用 API: POST http://127.0.0.1:8766/check
3. 健康检查：GET http://127.0.0.1:8766/health
"""

import json
import logging
import sys
import socketserver
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path

# 导入 MikeGuard 核心
sys.path.insert(0, str(Path(__file__).parent))
from mikeguard import MikeGuard

# ============================================================================
# 配置
# ============================================================================

CONFIG = {
    "host": "127.0.0.1",
    "port": 8766,
    "log_file": str(Path.home() / ".openclaw/workspace/MikeGuard/logs/server.log"),
}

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
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def do_GET(self):
        if self.path == '/health':
            self.send_json({
                "status": "ok",
                "service": "MikeGuard",
                "version": "1.0.0",
            })
        elif self.path == '/':
            self.send_json({
                "service": "MikeGuard",
                "version": "1.0.0",
                "endpoints": {
                    "GET /health": "健康检查",
                    "POST /check": "安全检查",
                }
            })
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
    
    # 初始化 MikeGuard
    guard = MikeGuard()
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
    
    print(f"\n🛡️  MikeGuard Server 已启动")
    print(f"   地址：http://{host}:{port}")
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
