#!/bin/bash
# 完整的后端重启和测试脚本

set -e

PROJECT_DIR="/Users/cmy/Desktop/游戏测评系统"
BACKEND_DIR="$PROJECT_DIR/backend"

echo "=========================================="
echo " 🔧 GameInsight Pro - 后端重启"
echo "=========================================="

# 1. 停止旧进程
echo "🛑 停止旧的后端进程..."
pkill -f "python3 -m app.main" 2>/dev/null || echo "   没有运行中的进程"
sleep 2

# 2. 清理旧日志
echo "🧹 清理旧日志..."
rm -f /tmp/gameinsight_backend.log

# 3. 进入后端目录
cd "$BACKEND_DIR"

# 4. 检查虚拟环境
if [ -d "venv" ]; then
    echo "✅ 激活虚拟环境..."
    source venv/bin/activate
else
    echo "⚠️  虚拟环境不存在，使用系统 Python"
fi

# 5. 检查依赖
echo "📦 检查依赖包..."
python3 -c "import fastapi, uvicorn, sqlalchemy, openai" 2>/dev/null || {
    echo "⚠️  缺少依赖，正在安装..."
    pip install -q fastapi uvicorn sqlalchemy pydantic-settings aiofiles python-multipart openai python-dotenv
}

# 6. 验证配置
echo "🔍 验证配置文件..."
if [ ! -f ".env" ]; then
    echo "❌ .env 文件不存在！"
    exit 1
fi

echo "   API Key: $(grep OPENAI_API_KEY .env | cut -d'=' -f2 | cut -c1-20)..."
echo "   Model: $(grep OPENAI_MODEL .env | cut -d'=' -f2)"
echo "   Base URL: $(grep OPENAI_BASE_URL .env | cut -d'=' -f2)"

# 7. 启动后端
echo ""
echo "🚀 启动后端服务..."
python3 -m app.main > /tmp/gameinsight_backend.log 2>&1 &
BACKEND_PID=$!
echo "   进程 PID: $BACKEND_PID"

# 8. 等待启动
echo "⏳ 等待服务启动..."
for i in {1..20}; do
    sleep 1
    if curl -s --max-time 1 http://localhost:8888/health > /dev/null 2>&1; then
        echo "✅ 后端启动成功！"
        break
    fi
    if [ $i -eq 20 ]; then
        echo "❌ 启动超时，查看日志："
        tail -20 /tmp/gameinsight_backend.log
        exit 1
    fi
    echo -n "."
done

# 9. 验证健康状态
echo ""
echo "🏥 健康检查..."
curl -s http://localhost:8888/health | python3 -m json.tool

# 10. 查看启动日志
echo ""
echo "📋 启动日志（最后 10 行）："
echo "----------------------------------------"
tail -10 /tmp/gameinsight_backend.log
echo "----------------------------------------"

echo ""
echo "=========================================="
echo " ✅ 后端服务已就绪"
echo "=========================================="
echo ""
echo "📍 服务地址: http://localhost:8888"
echo "📖 API 文档: http://localhost:8888/docs"
echo "📋 完整日志: tail -f /tmp/gameinsight_backend.log"
echo "🛑 停止服务: kill $BACKEND_PID"
echo ""
echo "💡 现在可以打开前端页面测试："
echo "   http://localhost:8080/analysis.html"
echo ""
