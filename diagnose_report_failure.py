#!/usr/bin/env python3
"""
诊断报告生成失败的原因
检查所有可能的问题点
"""
import sys
import os
import importlib.util

PROJECT_DIR = "/Users/cmy/Desktop/游戏测评系统"
BACKEND_DIR = f"{PROJECT_DIR}/backend"

sys.path.insert(0, BACKEND_DIR)

print("=" * 60)
print("🔍 报告生成失败诊断工具")
print("=" * 60)
print()

# 1. 检查文件完整性
print("1️⃣  检查关键文件")
print("-" * 60)

files_to_check = [
    "app/services/analysis_service.py",
    "app/ai/llm_analyzer.py",
    "app/ai/mock_analyzer.py",
    "app/api/v1/analyze.py",
    "app/api/v1/report.py",
    "app/models/task.py",
    "app/models/report.py",
    "app/config.py",
    ".env"
]

all_files_exist = True
for file in files_to_check:
    path = os.path.join(BACKEND_DIR, file)
    if os.path.exists(path):
        size = os.path.getsize(path)
        print(f"✅ {file} ({size} bytes)")
    else:
        print(f"❌ {file} - 文件不存在")
        all_files_exist = False

print()

if not all_files_exist:
    print("❌ 关键文件缺失，无法继续")
    sys.exit(1)

# 2. 检查 Python 依赖
print("2️⃣  检查 Python 依赖")
print("-" * 60)

dependencies = [
    "fastapi",
    "uvicorn",
    "sqlalchemy",
    "pydantic",
    "openai"
]

missing_deps = []
for dep in dependencies:
    try:
        __import__(dep)
        print(f"✅ {dep}")
    except ImportError:
        print(f"❌ {dep} - 未安装")
        missing_deps.append(dep)

print()

if missing_deps:
    print(f"⚠️  缺少依赖: {', '.join(missing_deps)}")
    print(f"安装命令: pip install {' '.join(missing_deps)}")
    print()

# 3. 检查配置
print("3️⃣  检查配置文件")
print("-" * 60)

env_path = os.path.join(BACKEND_DIR, ".env")
if os.path.exists(env_path):
    with open(env_path, 'r') as f:
        env_content = f.read()
    
    # 检查关键配置
    has_api_key = "OPENAI_API_KEY=" in env_content and not env_content.split("OPENAI_API_KEY=")[1].split("\n")[0].strip() == ""
    has_model = "OPENAI_MODEL=" in env_content
    has_base_url = "OPENAI_BASE_URL=" in env_content
    
    if has_api_key:
        api_key_line = [line for line in env_content.split("\n") if line.startswith("OPENAI_API_KEY=")][0]
        api_key = api_key_line.split("=")[1].strip()
        print(f"✅ OPENAI_API_KEY: {api_key[:20]}...")
    else:
        print(f"⚠️  OPENAI_API_KEY: 未配置（将使用模拟分析器）")
    
    if has_model:
        model_line = [line for line in env_content.split("\n") if line.startswith("OPENAI_MODEL=")][0]
        model = model_line.split("=")[1].strip()
        print(f"✅ OPENAI_MODEL: {model}")
    else:
        print(f"⚠️  OPENAI_MODEL: 未配置")
    
    if has_base_url:
        url_line = [line for line in env_content.split("\n") if line.startswith("OPENAI_BASE_URL=")][0]
        base_url = url_line.split("=")[1].strip()
        if base_url:
            print(f"✅ OPENAI_BASE_URL: {base_url}")
        else:
            print(f"ℹ️  OPENAI_BASE_URL: 使用默认")
else:
    print("❌ .env 文件不存在")

print()

# 4. 测试模块导入
print("4️⃣  测试模块导入")
print("-" * 60)

os.chdir(BACKEND_DIR)

try:
    from app.services.analysis_service import process_analysis
    print("✅ analysis_service.process_analysis")
except Exception as e:
    print(f"❌ analysis_service.process_analysis: {e}")

try:
    from app.ai.llm_analyzer import LLMAnalyzer
    print("✅ llm_analyzer.LLMAnalyzer")
except Exception as e:
    print(f"❌ llm_analyzer.LLMAnalyzer: {e}")

try:
    from app.ai.mock_analyzer import MockAnalyzer
    print("✅ mock_analyzer.MockAnalyzer")
except Exception as e:
    print(f"❌ mock_analyzer.MockAnalyzer: {e}")

try:
    from app.models.task import AnalysisTask, TaskStatus
    print("✅ models.task")
except Exception as e:
    print(f"❌ models.task: {e}")

try:
    from app.models.report import Report
    print("✅ models.report")
except Exception as e:
    print(f"❌ models.report: {e}")

print()

# 5. 测试分析器初始化
print("5️⃣  测试分析器初始化")
print("-" * 60)

try:
    from app.ai.llm_analyzer import LLMAnalyzer
    analyzer = LLMAnalyzer()
    if analyzer.is_available():
        print(f"✅ LLM 分析器可用")
        print(f"   模型: {analyzer.model}")
    else:
        print(f"⚠️  LLM 分析器不可用（将使用模拟分析器）")
except Exception as e:
    print(f"❌ LLM 分析器初始化失败: {e}")
    import traceback
    traceback.print_exc()

try:
    from app.ai.mock_analyzer import MockAnalyzer
    mock = MockAnalyzer()
    print(f"✅ 模拟分析器可用")
except Exception as e:
    print(f"❌ 模拟分析器初始化失败: {e}")

print()

# 6. 检查数据库
print("6️⃣  检查数据库")
print("-" * 60)

db_path = os.path.join(BACKEND_DIR, "gameinsight.db")
if os.path.exists(db_path):
    size = os.path.getsize(db_path)
    print(f"✅ 数据库文件存在 ({size} bytes)")
    
    # 尝试连接数据库
    try:
        import sqlite3
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 检查表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [row[0] for row in cursor.fetchall()]
        print(f"✅ 数据库表: {', '.join(tables)}")
        
        # 检查最近的任务
        if 'analysis_tasks' in tables:
            cursor.execute("SELECT task_id, status, progress, error_message FROM analysis_tasks ORDER BY created_at DESC LIMIT 3;")
            tasks = cursor.fetchall()
            if tasks:
                print(f"\n最近的任务:")
                for task in tasks:
                    task_id, status, progress, error = task
                    print(f"  - {task_id[:8]}... 状态:{status} 进度:{progress}%")
                    if error:
                        print(f"    错误: {error}")
        
        conn.close()
    except Exception as e:
        print(f"⚠️  数据库连接失败: {e}")
else:
    print(f"⚠️  数据库文件不存在（首次运行会自动创建）")

print()

# 7. 总结
print("=" * 60)
print("📊 诊断总结")
print("=" * 60)

issues = []

if not all_files_exist:
    issues.append("关键文件缺失")

if missing_deps:
    issues.append(f"缺少依赖: {', '.join(missing_deps)}")

if issues:
    print("❌ 发现问题:")
    for issue in issues:
        print(f"  - {issue}")
    print()
    print("💡 修复建议:")
    if missing_deps:
        print(f"  pip install {' '.join(missing_deps)}")
else:
    print("✅ 所有检查通过")
    print()
    print("💡 如果报告仍然生成失败，请:")
    print("  1. 重启后端服务")
    print("  2. 查看后端日志: tail -f /tmp/backend_test.log")
    print("  3. 执行完整测试: ./test_analysis_e2e.sh")

print("=" * 60)
