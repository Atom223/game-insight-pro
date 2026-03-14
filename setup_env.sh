#!/bin/bash
# 完整的环境配置和依赖安装脚本

set -e

PROJECT_DIR="/Users/cmy/Desktop/游戏测评系统"
BACKEND_DIR="$PROJECT_DIR/backend"

echo "=========================================="
echo " 🔧 GameInsight Pro - 环境配置"
echo "=========================================="
echo ""

cd "$BACKEND_DIR"

# 1. 创建虚拟环境
echo "步骤 1/4: 创建虚拟环境"
echo "----------------------------------------"
if [ -d "venv" ]; then
    echo "虚拟环境已存在"
else
    echo "正在创建虚拟环境..."
    python3 -m venv venv
    echo "✅ 虚拟环境创建成功"
fi
echo ""

# 2. 激活虚拟环境
echo "步骤 2/4: 激活虚拟环境"
echo "----------------------------------------"
source venv/bin/activate
echo "✅ 虚拟环境已激活"
echo "Python 路径: $(which python3)"
echo ""

# 3. 安装依赖
echo "步骤 3/4: 安装 Python 依赖"
echo "----------------------------------------"
pip3 install --upgrade pip
pip3 install fastapi uvicorn sqlalchemy pydantic-settings aiofiles python-multipart openai python-dotenv
echo "✅ 依赖安装完成"
echo ""

# 4. 验证安装
echo "步骤 4/4: 验证安装"
echo "----------------------------------------"
python3 -c "import fastapi; print('✅ fastapi')"
python3 -c "import sqlalchemy; print('✅ sqlalchemy')"
python3 -c "import openai; print('✅ openai')"
python3 -c "import pydantic_settings; print('✅ pydantic_settings')"
echo ""

echo "=========================================="
echo " ✅ 环境配置完成"
echo "=========================================="
echo ""
echo "💡 下一步："
echo "   1. 启动后端:"
echo "      cd $BACKEND_DIR"
echo "      source venv/bin/activate"
echo "      python3 -m app.main"
echo ""
echo "   2. 或使用一键启动脚本:"
echo "      cd $PROJECT_DIR"
echo "      ./start_with_venv.sh"
echo ""
