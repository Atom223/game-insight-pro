#!/usr/bin/env python3
"""
完整的端到端诊断脚本
检查从前端到后端的完整链路
"""
import urllib.request
import urllib.error
import json
import time

BACKEND_URL = "http://localhost:8888"
FRONTEND_URL = "http://localhost:8080"

def test_backend_health():
    """测试后端健康"""
    print("=" * 60)
    print("1️⃣  测试后端健康状态")
    print("=" * 60)
    try:
        req = urllib.request.Request(f"{BACKEND_URL}/health")
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())
            print(f"✅ 后端服务正常")
            print(f"   状态: {data.get('status')}")
            print(f"   数据库: {data.get('database')}")
            print(f"   Redis: {data.get('redis')}")
            return True
    except urllib.error.URLError as e:
        print(f"❌ 后端服务异常: {e.reason}")
        print(f"\n💡 请先启动后端:")
        print(f"   cd backend && python3 -m app.main")
        return False
    except Exception as e:
        print(f"❌ 未知错误: {e}")
        return False

def test_cors():
    """测试 CORS 配置"""
    print("\n" + "=" * 60)
    print("2️⃣  测试 CORS 配置")
    print("=" * 60)
    try:
        req = urllib.request.Request(
            f"{BACKEND_URL}/health",
            headers={
                'Origin': 'http://localhost:8080',
                'Access-Control-Request-Method': 'GET'
            }
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            cors_header = resp.headers.get('Access-Control-Allow-Origin')
            if cors_header:
                print(f"✅ CORS 已配置")
                print(f"   Allow-Origin: {cors_header}")
            else:
                print(f"⚠️  未检测到 CORS 头")
            return True
    except Exception as e:
        print(f"❌ CORS 测试失败: {e}")
        return False

def test_task_list():
    """测试任务列表接口"""
    print("\n" + "=" * 60)
    print("3️⃣  测试任务列表接口")
    print("=" * 60)
    try:
        req = urllib.request.Request(f"{BACKEND_URL}/api/v1/analyze/list")
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())
            if data.get('code') == 200:
                tasks = data.get('data', {}).get('tasks', [])
                print(f"✅ 任务列表接口正常")
                print(f"   任务数量: {len(tasks)}")
                if tasks:
                    latest = tasks[0]
                    print(f"   最新任务:")
                    print(f"     - ID: {latest.get('task_id')}")
                    print(f"     - 状态: {latest.get('status')}")
                    print(f"     - 进度: {latest.get('progress')}%")
                    
                    # 如果有已完成的任务，测试报告接口
                    if latest.get('status') == 'completed':
                        return test_report(latest.get('task_id'))
                return True
            else:
                print(f"⚠️  接口返回异常: {data}")
                return False
    except Exception as e:
        print(f"❌ 任务列表接口失败: {e}")
        return False

def test_report(task_id):
    """测试报告接口"""
    print("\n" + "=" * 60)
    print("4️⃣  测试报告接口")
    print("=" * 60)
    try:
        url = f"{BACKEND_URL}/api/v1/report/by-task/{task_id}"
        print(f"   请求 URL: {url}")
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())
            if data.get('code') == 200:
                report = data.get('data', {})
                print(f"✅ 报告接口正常")
                print(f"   报告 ID: {report.get('report_id')}")
                print(f"   游戏名称: {report.get('game_name')}")
                print(f"   分析等级: {report.get('level')}")
                
                content = report.get('content', {})
                sections = content.get('sections', [])
                print(f"   报告章节: {len(sections)} 个")
                
                if 'summary' in content:
                    summary = content['summary']
                    print(f"   摘要:")
                    print(f"     - 美术风格: {summary.get('style')}")
                    print(f"     - 玩法类型: {summary.get('gameplay')}")
                    print(f"     - 综合评分: {summary.get('overall_score')}")
                return True
            else:
                print(f"⚠️  报告接口返回异常: {data}")
                return False
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        print(f"❌ HTTP 错误 {e.code}: {body[:200]}")
        return False
    except Exception as e:
        print(f"❌ 报告接口失败: {e}")
        return False

def test_frontend():
    """测试前端服务"""
    print("\n" + "=" * 60)
    print("5️⃣  测试前端服务")
    print("=" * 60)
    try:
        req = urllib.request.Request(f"{FRONTEND_URL}/analysis.html")
        with urllib.request.urlopen(req, timeout=5) as resp:
            html = resp.read().decode()
            if 'GameInsight' in html:
                print(f"✅ 前端页面可访问")
                print(f"   URL: {FRONTEND_URL}/analysis.html")
                return True
            else:
                print(f"⚠️  页面内容异常")
                return False
    except urllib.error.URLError as e:
        print(f"❌ 前端服务未运行: {e.reason}")
        print(f"\n💡 请启动前端服务器:")
        print(f"   python3 -m http.server 8080")
        return False
    except Exception as e:
        print(f"❌ 前端测试失败: {e}")
        return False

def main():
    print("🔍 GameInsight Pro - 完整链路诊断")
    print("=" * 60)
    print()
    
    results = []
    
    # 1. 后端健康
    results.append(("后端健康", test_backend_health()))
    
    if not results[0][1]:
        print("\n❌ 后端未运行，无法继续测试")
        return
    
    # 2. CORS
    results.append(("CORS配置", test_cors()))
    
    # 3. 任务列表
    results.append(("任务列表", test_task_list()))
    
    # 4. 前端服务
    results.append(("前端服务", test_frontend()))
    
    # 总结
    print("\n" + "=" * 60)
    print("📊 诊断结果汇总")
    print("=" * 60)
    
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{status}  {name}")
    
    all_pass = all(r[1] for r in results)
    
    print("\n" + "=" * 60)
    if all_pass:
        print("✅ 所有测试通过！系统运行正常。")
        print("\n💡 如果前端仍报错，请:")
        print("   1. 清除浏览器缓存（Ctrl+Shift+R）")
        print("   2. 打开浏览器控制台（F12）查看详细错误")
        print("   3. 确认使用 http://localhost:8080 访问")
    else:
        print("❌ 部分测试失败，请根据上述提示修复")
    print("=" * 60)

if __name__ == "__main__":
    main()
