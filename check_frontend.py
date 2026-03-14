#!/usr/bin/env python3
"""
前端页面诊断和测试脚本
检查 analysis.html 是否存在并可访问
"""
import os
import http.server
import socketserver
import threading
import time
import urllib.request
import json

PROJECT_DIR = "/Users/cmy/Desktop/游戏测评系统"
FRONTEND_PORT = 8080
BACKEND_URL = "http://localhost:8888"

def check_files():
    """检查必要的前端文件"""
    print("=" * 60)
    print("📁 检查前端文件")
    print("=" * 60)
    
    files_to_check = [
        "analysis.html",
        "analysis-style.css",
        "analysis-script-new.js",
        "index.html"
    ]
    
    missing = []
    for f in files_to_check:
        path = os.path.join(PROJECT_DIR, f)
        if os.path.exists(path):
            size = os.path.getsize(path)
            print(f"✅ {f} ({size} bytes)")
        else:
            print(f"❌ {f} - 文件不存在")
            missing.append(f)
    
    if missing:
        print(f"\n⚠️  缺少 {len(missing)} 个文件")
        return False
    return True

def check_backend():
    """检查后端服务"""
    print("\n" + "=" * 60)
    print("🔍 检查后端服务")
    print("=" * 60)
    
    try:
        req = urllib.request.Request(f"{BACKEND_URL}/health")
        with urllib.request.urlopen(req, timeout=3) as resp:
            data = json.loads(resp.read().decode())
            print(f"✅ 后端服务正常")
            print(f"   状态: {data.get('status')}")
            print(f"   数据库: {data.get('database')}")
            return True
    except Exception as e:
        print(f"❌ 后端服务异常: {e}")
        print(f"\n💡 请先启动后端:")
        print(f"   cd {PROJECT_DIR}/backend")
        print(f"   python3 -m app.main")
        return False

def start_frontend_server():
    """启动前端服务器"""
    print("\n" + "=" * 60)
    print("🌐 启动前端服务器")
    print("=" * 60)
    
    os.chdir(PROJECT_DIR)
    
    class MyHandler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, format, *args):
            pass  # 静默日志
    
    try:
        with socketserver.TCPServer(("", FRONTEND_PORT), MyHandler) as httpd:
            print(f"✅ 前端服务器启动成功")
            print(f"   地址: http://localhost:{FRONTEND_PORT}")
            print(f"\n📍 访问以下地址测试:")
            print(f"   主页: http://localhost:{FRONTEND_PORT}/index.html")
            print(f"   分析页: http://localhost:{FRONTEND_PORT}/analysis.html")
            print(f"\n按 Ctrl+C 停止服务器")
            print("=" * 60)
            httpd.serve_forever()
    except OSError as e:
        if "Address already in use" in str(e):
            print(f"⚠️  端口 {FRONTEND_PORT} 已被占用")
            print(f"   前端服务器可能已在运行")
            print(f"   访问: http://localhost:{FRONTEND_PORT}/analysis.html")
        else:
            print(f"❌ 启动失败: {e}")

def main():
    print("🎮 GameInsight Pro - 前端诊断工具")
    print("=" * 60)
    
    # 1. 检查文件
    if not check_files():
        print("\n❌ 前端文件不完整，无法继续")
        return
    
    # 2. 检查后端
    backend_ok = check_backend()
    if not backend_ok:
        print("\n⚠️  后端未运行，前端功能将受限")
        input("\n按 Enter 继续启动前端服务器（仅查看页面）...")
    
    # 3. 启动前端服务器
    try:
        start_frontend_server()
    except KeyboardInterrupt:
        print("\n\n👋 前端服务器已停止")

if __name__ == "__main__":
    main()
