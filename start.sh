#!/bin/bash
# MikeGuard 启动脚本

MIKEGUARD_DIR="$HOME/.openclaw/workspace/MikeGuard"
SERVER_SCRIPT="$MIKEGUARD_DIR/src/mikeguard_server.py"
PID_FILE="/tmp/mikeguard.pid"
LOG_FILE="$MIKEGUARD_DIR/logs/server.log"

mkdir -p "$MIKEGUARD_DIR/logs"

start() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            echo "✅ MikeGuard 已经在运行 (PID: $PID)"
            return 0
        fi
    fi
    
    echo "🚀 启动 MikeGuard Server..."
    cd "$MIKEGUARD_DIR/src"
    nohup python3 mikeguard_server.py > "$LOG_FILE" 2>&1 &
    PID=$!
    echo $PID > "$PID_FILE"
    
    sleep 2
    
    if ps -p "$PID" > /dev/null 2>&1; then
        echo "✅ MikeGuard 启动成功 (PID: $PID)"
        echo ""
        echo "📊 服务信息:"
        echo "   地址：http://127.0.0.1:8766"
        echo "   健康检查：http://127.0.0.1:8766/health"
        echo "   日志：$LOG_FILE"
        echo ""
        echo "📝 测试命令:"
        echo "   curl http://127.0.0.1:8766/health"
        echo "   curl -X POST http://127.0.0.1:8766/check -H 'Content-Type: application/json' -d '{\"user_id\":\"test\",\"content\":\"你好\"}'"
        return 0
    else
        echo "❌ MikeGuard 启动失败"
        echo "查看日志：tail -f $LOG_FILE"
        return 1
    fi
}

stop() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            echo "🛑 停止 MikeGuard (PID: $PID)..."
            kill "$PID"
            sleep 2
            if ! ps -p "$PID" > /dev/null 2>&1; then
                echo "✅ MikeGuard 已停止"
                rm -f "$PID_FILE"
                return 0
            else
                echo "⚠️  强制停止..."
                kill -9 "$PID"
                rm -f "$PID_FILE"
                echo "✅ MikeGuard 已强制停止"
                return 0
            fi
        else
            echo "⚠️  MikeGuard 未运行"
            rm -f "$PID_FILE"
            return 0
        fi
    else
        echo "ℹ️  MikeGuard 未运行"
        return 0
    fi
}

status() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            echo "✅ MikeGuard 正在运行 (PID: $PID)"
            return 0
        else
            echo "⚠️  MikeGuard PID 文件存在但进程不存在"
            rm -f "$PID_FILE"
            return 1
        fi
    else
        echo "❌ MikeGuard 未运行"
        return 1
    fi
}

logs() {
    if [ -f "$LOG_FILE" ]; then
        tail -f "$LOG_FILE"
    else
        echo "❌ 日志文件不存在"
        return 1
    fi
}

case "${1:-status}" in
    start)
        start
        ;;
    stop)
        stop
        ;;
    restart)
        stop
        sleep 1
        start
        ;;
    status)
        status
        ;;
    logs)
        logs
        ;;
    *)
        echo "MikeGuard 管理脚本"
        echo ""
        echo "用法：$0 {start|stop|restart|status|logs}"
        echo ""
        echo "命令:"
        echo "  start   - 启动 MikeGuard Server"
        echo "  stop    - 停止 MikeGuard Server"
        echo "  restart - 重启 MikeGuard Server"
        echo "  status  - 查看运行状态"
        echo "  logs    - 查看实时日志"
        exit 1
        ;;
esac
