#!/bin/bash
# 一键修复并测试 - 最简单的方式

echo "🔧 GameInsight Pro - 一键修复并测试"
echo "========================================"
echo ""

PROJECT_DIR="/Users/cmy/Desktop/游戏测评系统"
cd "$PROJECT_DIR"

# 设置脚本权限
chmod +x restart_backend.sh 2>/dev/null

echo "步骤 1/3: 重启后端服务..."
echo "----------------------------------------"
./restart_backend.sh

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ 后端启动失败，请查看错误信息"
    exit 1
fi

echo ""
echo "步骤 2/3: 等待 3 秒..."
sleep 3

echo ""
echo "步骤 3/3: 启动前端服务器..."
echo "----------------------------------------"
echo ""
echo "✅ 准备就绪！"
echo ""
echo "📍 请在浏览器中打开:"
echo "   http://localhost:8080/analysis.html"
echo ""
echo "💡 测试步骤:"
echo "   1. 上传游戏截图"
echo "   2. 选择分析等级（推荐：简单版）"
echo "   3. 点击开始分析"
echo "   4. 等待 2-3 分钟"
echo "   5. 查看生成的报告"
echo ""
echo "🛑 按 Ctrl+C 停止前端服务器"
echo "========================================"
echo ""

# 启动前端服务器
python3 -m http.server 8080
