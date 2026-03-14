#!/bin/bash
# 一键测试脚本 - 自动启动后端并执行测试

set -e

PROJECT_DIR="/Users/cmy/Desktop/游戏测评系统"
BACKEND_DIR="$PROJECT_DIR/backend"

echo "=========================================="
echo " 🧪 GameInsight Pro - 一键测试"
echo "=========================================="
echo ""

# 1. 检查后端是否已运行
echo "📡 检查后端服务..."
if curl -s --max-time 2 http://localhost:8888/health > /dev/null 2>&1; then
    echo "✅ 后端服务已运行"
else
    echo "⚠️  后端服务未运行，正在启动..."
    
    # 启动后端
    cd "$BACKEND_DIR"
    
    # 如果有虚拟环境，激活它
    if [ -d "venv" ]; then
        source venv/bin/activate
    fi
    
    # 后台启动
    python3 -m app.main > /tmp/gameinsight_backend.log 2>&1 &
    BACKEND_PID=$!
    echo "   后端 PID: $BACKEND_PID"
    
    # 等待启动
    echo "   等待后端启动..."
    for i in {1..15}; do
        sleep 1
        if curl -s --max-time 1 http://localhost:8888/health > /dev/null 2>&1; then
            echo "✅ 后端启动成功"
            break
        fi
        echo -n "."
    done
    echo ""
fi

# 2. 验证后端健康
echo ""
echo "🔍 验证后端健康状态..."
HEALTH=$(curl -s http://localhost:8888/health)
echo "$HEALTH" | python3 -m json.tool 2>/dev/null || echo "$HEALTH"

# 3. 测试 DeepSeek API
echo ""
echo "=========================================="
echo " 测试 1: DeepSeek API 连通性"
echo "=========================================="
python3 "$PROJECT_DIR/test_deepseek.py"

# 4. 测试完整分析流程
echo ""
echo "=========================================="
echo " 测试 2: 完整分析流程"
echo "=========================================="
python3 "$PROJECT_DIR/test_full_analysis.py"

echo ""
echo "=========================================="
echo " ✅ 所有测试完成"
echo "=========================================="
echo ""
echo "💡 提示："
echo "   - 后端日志: /tmp/gameinsight_backend.log"
echo "   - 查看日志: tail -f /tmp/gameinsight_backend.log"
echo "   - 停止后端: kill $BACKEND_PID"
echo ""
