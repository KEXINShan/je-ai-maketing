#!/usr/bin/env python3
"""
企业对账函系统启动脚本
"""

import os
import sys
import subprocess
import webbrowser
import time
from pathlib import Path

def check_python_version():
    """检查Python版本"""
    if sys.version_info < (3, 8):
        print("❌ 错误: 需要Python 3.8或更高版本")
        print(f"当前版本: {sys.version}")
        return False
    print(f"✅ Python版本检查通过: {sys.version}")
    return True

def install_dependencies():
    """安装依赖包"""
    print("📦 正在检查和安装依赖包...")
    
    requirements_file = Path(__file__).parent / "requirements_statement.txt"
    
    if not requirements_file.exists():
        print("❌ 错误: requirements_statement.txt文件不存在")
        return False
    
    try:
        # 升级pip
        subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], 
                      check=True, capture_output=True)
        
        # 安装依赖
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(requirements_file)], 
                      check=True, capture_output=True)
        
        print("✅ 依赖包安装完成")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 依赖包安装失败: {e}")
        return False

def check_directories():
    """检查和创建必要的目录"""
    print("📁 正在检查目录结构...")
    
    base_dir = Path(__file__).parent
    required_dirs = [
        "output/reconciliation",
        "logs",
        "storage/reconciliation",
        "core/reconciliation/templates"
    ]
    
    for dir_path in required_dirs:
        full_path = base_dir / dir_path
        full_path.mkdir(parents=True, exist_ok=True)
        print(f"✅ 目录已创建: {dir_path}")
    
    return True

def start_server():
    """启动服务器"""
    print("🚀 正在启动企业对账函系统...")
    
    main_app = Path(__file__).parent / "main_statement_app.py"
    
    if not main_app.exists():
        print("❌ 错误: main_statement_app.py文件不存在")
        return False
    
    try:
        # 启动服务器
        process = subprocess.Popen([
            sys.executable, str(main_app)
        ], cwd=str(Path(__file__).parent))
        
        print("⏳ 等待服务器启动...")
        time.sleep(3)
        
        # 打开浏览器
        print("🌐 正在打开浏览器...")
        webbrowser.open("http://localhost:8000")
        
        print("✅ 企业对账函系统已启动!")
        print("📍 访问地址: http://localhost:8000")
        print("📚 API文档: http://localhost:8000/docs")
        print("🔄 系统状态: http://localhost:8000/health")
        print("\n按 Ctrl+C 停止服务器")
        
        # 等待进程结束
        process.wait()
        
    except KeyboardInterrupt:
        print("\n🛑 正在停止服务器...")
        process.terminate()
        print("✅ 服务器已停止")
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        return False
    
    return True

def show_system_info():
    """显示系统信息"""
    print("=" * 60)
    print("🏢 企业对账函管理系统")
    print("=" * 60)
    print("📋 功能特性:")
    print("  • 企业对账函自动生成")
    print("  • PDF/Word文档输出")
    print("  • 邮件发送功能")
    print("  • 实时预览功能")
    print("  • 客户信息管理")
    print("  • 信阳系统API集成")
    print()
    print("🔧 技术栈:")
    print("  • FastAPI (Web框架)")
    print("  • Python-docx (Word文档)")
    print("  • ReportLab (PDF生成)")
    print("  • SMTP (邮件发送)")
    print("  • HTML/CSS/JavaScript (前端)")
    print()
    print("📁 项目结构:")
    print("  • core/doc_tools/ - 文档处理工具")
    print("  • core/reconciliation/ - 智能对账模块")
    print("  • templates/ - 前端模板")
    print("  • output/ - 生成文件输出")
    print("=" * 60)
    print()

def main():
    """主函数"""
    show_system_info()
    
    # 检查Python版本
    if not check_python_version():
        input("按回车键退出...")
        return
    
    # 检查目录结构
    if not check_directories():
        input("按回车键退出...")
        return
    
    # 询问是否安装依赖
    install_deps = input("是否需要安装/更新依赖包? (y/N): ").lower().strip()
    if install_deps in ['y', 'yes', '是']:
        if not install_dependencies():
            input("按回车键退出...")
            return
    
    # 启动服务器
    start_server()

if __name__ == "__main__":
    main()