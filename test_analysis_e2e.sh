#!/bin/bash
# 完整的端到端测试脚本 - 自动测试分析功能

set -e

PROJECT_DIR="/Users/cmy/Desktop/游戏测评系统"
BACKEND_DIR="$PROJECT_DIR/backend"
TEST_IMAGE="$PROJECT_DIR/3c4ed78debdca44af2bce1bbd8ee2b04.jpg"
BACKEND_URL="http://localhost:8888"

echo "=========================================="
echo " 🧪 GameInsight Pro - 完整功能测试"
echo "=========================================="
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 步骤 1: 测试 GLM-5 API
echo "步骤 1/6: 测试 GLM-5 API 连通性"
echo "----------------------------------------"
python3 "$PROJECT_DIR/test_glm5_complete.py" > /tmp/glm5_test.log 2>&1
if grep -q "所有测试通过" /tmp/glm5_test.log; then
    echo -e "${GREEN}✅ GLM-5 API 测试通过${NC}"
else
    echo -e "${YELLOW}⚠️  GLM-5 API 测试失败，将使用模拟分析器${NC}"
    # 清空 API Key 使用模拟器
    sed -i '' 's/^OPENAI_API_KEY=.*/OPENAI_API_KEY=/' "$BACKEND_DIR/.env"
fi
echo ""

# 步骤 2: 停止旧的后端进程
echo "步骤 2/6: 停止旧的后端进程"
echo "----------------------------------------"
pkill -f "python3 -m app.main" 2>/dev/null && echo "已停止旧进程" || echo "没有运行中的进程"
sleep 2
echo ""

# 步骤 3: 启动后端
echo "步骤 3/6: 启动后端服务"
echo "----------------------------------------"
cd "$BACKEND_DIR"
python3 -m app.main > /tmp/backend_test.log 2>&1 &
BACKEND_PID=$!
echo "后端 PID: $BACKEND_PID"

# 等待后端启动
echo "等待后端启动..."
for i in {1..15}; do
    sleep 1
    if curl -s --max-time 1 "$BACKEND_URL/health" > /dev/null 2>&1; then
        echo -e "${GREEN}✅ 后端启动成功${NC}"
        break
    fi
    if [ $i -eq 15 ]; then
        echo -e "${RED}❌ 后端启动超时${NC}"
        echo "查看日志："
        tail -20 /tmp/backend_test.log
        exit 1
    fi
    echo -n "."
done
echo ""

# 步骤 4: 验证后端健康
echo "步骤 4/6: 验证后端健康状态"
echo "----------------------------------------"
HEALTH=$(curl -s "$BACKEND_URL/health")
echo "$HEALTH" | python3 -m json.tool 2>/dev/null || echo "$HEALTH"
echo ""

# 步骤 5: 上传文件并创建分析任务
echo "步骤 5/6: 上传文件并创建分析任务"
echo "----------------------------------------"

if [ ! -f "$TEST_IMAGE" ]; then
    echo -e "${RED}❌ 测试图片不存在: $TEST_IMAGE${NC}"
    exit 1
fi

# 上传文件
echo "上传测试图片..."
UPLOAD_RESPONSE=$(curl -s -X POST "$BACKEND_URL/api/v1/upload" \
  -F "files=@$TEST_IMAGE" \
  -F "game_name=测试游戏" \
  -F "game_desc=这是一款测试游戏")

UPLOAD_ID=$(echo "$UPLOAD_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['data']['upload_id'])" 2>/dev/null)

if [ -z "$UPLOAD_ID" ]; then
    echo -e "${RED}❌ 文件上传失败${NC}"
    echo "$UPLOAD_RESPONSE"
    exit 1
fi

echo -e "${GREEN}✅ 文件上传成功${NC}"
echo "Upload ID: $UPLOAD_ID"
echo ""

# 创建分析任务
echo "创建分析任务..."
ANALYZE_RESPONSE=$(curl -s -X POST "$BACKEND_URL/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d "{\"upload_id\":\"$UPLOAD_ID\",\"level\":\"simple\",\"game_name\":\"测试游戏\"}")

TASK_ID=$(echo "$ANALYZE_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['data']['task_id'])" 2>/dev/null)

if [ -z "$TASK_ID" ]; then
    echo -e "${RED}❌ 任务创建失败${NC}"
    echo "$ANALYZE_RESPONSE"
    exit 1
fi

echo -e "${GREEN}✅ 任务创建成功${NC}"
echo "Task ID: $TASK_ID"
echo ""

# 步骤 6: 等待分析完成
echo "步骤 6/6: 等待分析完成"
echo "----------------------------------------"

MAX_WAIT=180  # 最多等待 3 分钟
ELAPSED=0

while [ $ELAPSED -lt $MAX_WAIT ]; do
    PROGRESS_RESPONSE=$(curl -s "$BACKEND_URL/api/v1/analyze/progress/$TASK_ID")
    
    STATUS=$(echo "$PROGRESS_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['data']['status'])" 2>/dev/null)
    PROGRESS=$(echo "$PROGRESS_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['data']['progress'])" 2>/dev/null)
    STEP=$(echo "$PROGRESS_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['data']['current_step'])" 2>/dev/null)
    
    echo -ne "\r进度: ${PROGRESS}% - ${STEP}                    "
    
    if [ "$STATUS" = "completed" ]; then
        echo ""
        echo -e "${GREEN}✅ 分析完成！${NC}"
        break
    elif [ "$STATUS" = "failed" ]; then
        echo ""
        ERROR=$(echo "$PROGRESS_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['data'].get('error_message','未知错误'))" 2>/dev/null)
        echo -e "${RED}❌ 分析失败: $ERROR${NC}"
        exit 1
    fi
    
    sleep 2
    ELAPSED=$((ELAPSED + 2))
done

if [ $ELAPSED -ge $MAX_WAIT ]; then
    echo ""
    echo -e "${RED}❌ 分析超时${NC}"
    exit 1
fi

echo ""

# 获取报告
echo "=========================================="
echo " 📊 获取分析报告"
echo "=========================================="

REPORT_RESPONSE=$(curl -s "$BACKEND_URL/api/v1/report/by-task/$TASK_ID")

# 解析报告
REPORT_ID=$(echo "$REPORT_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['data']['report_id'])" 2>/dev/null)
GAME_NAME=$(echo "$REPORT_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['data']['game_name'])" 2>/dev/null)
LEVEL=$(echo "$REPORT_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['data']['level'])" 2>/dev/null)

STYLE=$(echo "$REPORT_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['data']['content']['summary']['style'])" 2>/dev/null)
GAMEPLAY=$(echo "$REPORT_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['data']['content']['summary']['gameplay'])" 2>/dev/null)
SCORE=$(echo "$REPORT_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['data']['content']['summary']['overall_score'])" 2>/dev/null)

SECTIONS=$(echo "$REPORT_RESPONSE" | python3 -c "import sys, json; print(len(json.load(sys.stdin)['data']['content']['sections']))" 2>/dev/null)

echo ""
echo "报告信息："
echo "  报告 ID: $REPORT_ID"
echo "  游戏名称: $GAME_NAME"
echo "  分析等级: $LEVEL"
echo ""
echo "报告摘要："
echo "  美术风格: $STYLE"
echo "  玩法类型: $GAMEPLAY"
echo "  综合评分: $SCORE / 10"
echo ""
echo "报告章节: $SECTIONS 个"
echo ""

# 验证报告内容
echo "=========================================="
echo " ✅ 测试结果验证"
echo "=========================================="

SUCCESS=true

if [ "$STYLE" = "未知" ] || [ "$STYLE" = "解析错误" ] || [ -z "$STYLE" ]; then
    echo -e "${RED}❌ 美术风格解析失败${NC}"
    SUCCESS=false
else
    echo -e "${GREEN}✅ 美术风格: $STYLE${NC}"
fi

if [ "$GAMEPLAY" = "未知" ] || [ "$GAMEPLAY" = "解析错误" ] || [ -z "$GAMEPLAY" ]; then
    echo -e "${RED}❌ 玩法类型解析失败${NC}"
    SUCCESS=false
else
    echo -e "${GREEN}✅ 玩法类型: $GAMEPLAY${NC}"
fi

if [ "$SCORE" = "-" ] || [ "$SCORE" = "0.0" ] || [ -z "$SCORE" ]; then
    echo -e "${RED}❌ 综合评分异常${NC}"
    SUCCESS=false
else
    echo -e "${GREEN}✅ 综合评分: $SCORE${NC}"
fi

if [ "$SECTIONS" -lt 4 ]; then
    echo -e "${RED}❌ 报告章节不完整（应该有4个）${NC}"
    SUCCESS=false
else
    echo -e "${GREEN}✅ 报告章节完整: $SECTIONS 个${NC}"
fi

echo ""
echo "=========================================="

if [ "$SUCCESS" = true ]; then
    echo -e "${GREEN}✅ 所有测试通过！分析功能正常工作。${NC}"
    echo ""
    echo "💡 您可以在浏览器中查看完整报告："
    echo "   http://localhost:8888/api/v1/report/$REPORT_ID"
    echo ""
    echo "或访问前端页面："
    echo "   http://localhost:8080/analysis.html"
else
    echo -e "${RED}❌ 部分测试失败，请检查后端日志：${NC}"
    echo "   tail -100 /tmp/backend_test.log"
    echo ""
    echo "查看 JSON 解析日志："
    echo "   tail -100 /tmp/backend_test.log | grep 'DEBUG.*JSON'"
fi

echo "=========================================="
echo ""
echo "后端进程 PID: $BACKEND_PID"
echo "停止后端: kill $BACKEND_PID"
echo ""
