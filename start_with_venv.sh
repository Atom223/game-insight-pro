#!/bin/bash
# 使用虚拟环境启动后端

PROJECT_DIR="/Users/cmy/Desktop/游戏测评系统"
BACKEND_DIR="$PROJECT_DIR/backend"

echo "🚀 启动 GameInsight Pro 后端（虚拟环境）"
echo "=========================================="

# 停止旧进程
echo "停止旧进程..."
pkill -f "python3 -m app.main" 2>/dev/null && echo "✅ 已停止旧进程" || echo "没有运行中的进程"
sleep 2

# 进入后端目录
cd "$BACKEND_DIR"

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "❌ 虚拟环境不存在，请先运行: ./setup_env.sh"
    exit 1
fi

# 激活虚拟环境
echo "激活虚拟环境..."
source venv/bin/activate

# 启动后端
echo "启动后端服务..."
python3 -m app.main > /tmp/backend_venv.log 2>&1 &
BACKEND_PID=$!

echo "后端 PID: $BACKEND_PID"
echo ""

# 等待启动
echo "等待服务启动..."
for i in {1..15}; do
    sleep 1
    if curl -s --max-time 1 http://localhost:8888/health > /dev/null 2>&1; then
        echo "✅ 后端启动成功！"
        echo ""
        echo "服务地址: http://localhost:8888"
        echo "API 文档: http://localhost:8888/docs"
        echo "查看日志: tail -f /tmp/backend_venv.log"
        echo "停止服务: kill $BACKEND_PID"
        echo ""
        exit 0
    fi
    echo -n "."
done

echo ""
echo "❌ 启动超时，查看日志："
tail -20 /tmp/backend_venv.log
exit 1
