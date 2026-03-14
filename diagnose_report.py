#!/usr/bin/env python3
"""
诊断报告生成失败的原因
"""
import sys
import os

PROJECT_DIR = "/Users/cmy/Desktop/游戏测评系统"
BACKEND_DIR = f"{PROJECT_DIR}/backend"
sys.path.insert(0, BACKEND_DIR)

print("🔍 报告生成失败诊断")
print("=" * 60)

# 1. 检查文件
print("\n1. 检查关键文件")
files = [
    "app/services/analysis_service.py",
    "app/ai/llm_analyzer.py",
    "app/ai/mock_analyzer.py",
    ".env"
]

for f in files:
    path = os.path.join(BACKEND_DIR, f)
    exists = os.path.exists(path)
    print(f"{'✅' if exists else '❌'} {f}")

# 2. 检查依赖
print("\n2. 检查依赖")
deps = ["fastapi", "sqlalchemy", "openai"]
for dep in deps:
    try:
        __import__(dep)
        print(f"✅ {dep}")
    except:
        print(f"❌ {dep}")

# 3. 测试导入
print("\n3. 测试模块导入")
os.chdir(BACKEND_DIR)

try:
    from app.services.analysis_service import process_analysis
    print("✅ analysis_service")
except Exception as e:
    print(f"❌ analysis_service: {e}")

try:
    from app.ai.llm_analyzer import LLMAnalyzer
    print("✅ llm_analyzer")
except Exception as e:
    print(f"❌ llm_analyzer: {e}")

try:
    from app.ai.mock_analyzer import MockAnalyzer
    print("✅ mock_analyzer")
except Exception as e:
    print(f"❌ mock_analyzer: {e}")

# 4. 测试分析器
print("\n4. 测试分析器初始化")
try:
    from app.ai.llm_analyzer import LLMAnalyzer
    analyzer = LLMAnalyzer()
    if analyzer.is_available():
        print(f"✅ LLM 分析器可用 (模型: {analyzer.model})")
    else:
        print(f"⚠️  LLM 分析器不可用")
except Exception as e:
    print(f"❌ LLM 初始化失败: {e}")

try:
    from app.ai.mock_analyzer import MockAnalyzer
    mock = MockAnalyzer()
    print(f"✅ 模拟分析器可用")
except Exception as e:
    print(f"❌ 模拟分析器失败: {e}")

print("\n" + "=" * 60)
print("💡 如果所有检查通过，请运行完整测试:")
print("   ./test_analysis_e2e.sh")
