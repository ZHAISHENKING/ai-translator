#!/usr/bin/env python3
"""
API服务启动脚本
提供开发和生产环境的启动选项
"""

import os
import sys
import argparse
import subprocess
from pathlib import Path
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


def check_dependencies():
    """检查依赖是否安装"""
    try:
        import fastapi
        import uvicorn
        print("✅ FastAPI依赖检查通过")
        return True
    except ImportError as e:
        print("❌ 缺少依赖: {}".format(e))
        print("💡 请运行: pip install fastapi uvicorn[standard]")
        return False


def check_configuration():
    """检查配置"""
    issues = []
    
    # 检查API密钥
    dashscope_key = os.getenv("DASHSCOPE_API_KEY")
    if not dashscope_key or dashscope_key == "your_dashscope_api_key_here":
        issues.append("未配置通义千问API密钥 (DASHSCOPE_API_KEY)")
    
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")
    if not anthropic_key or anthropic_key == "your_anthropic_api_key_here":
        issues.append("未配置Anthropic API密钥 (ANTHROPIC_API_KEY)")
    
    if len(issues) == 2:
        print("❌ 配置检查失败: 至少需要配置一个API密钥")
        for issue in issues:
            print("   - {}".format(issue))
        return False
    elif issues:
        print("⚠️ 配置警告:")
        for issue in issues:
            print("   - {}".format(issue))
        print("✅ 至少有一个API密钥已配置，可以继续")
    else:
        print("✅ 配置检查通过")
    
    return True


def start_development_server(host="127.0.0.1", port=8000, reload=True):
    """启动开发服务器"""
    print("🚀 启动开发服务器...")
    print("   地址: http://{}:{}".format(host, port))
    print("   API文档: http://{}:{}/docs".format(host, port))
    print("   ReDoc: http://{}:{}/redoc".format(host, port))
    print()
    
    # 设置环境变量
    env = os.environ.copy()
    env.update({
        "API_HOST": host,
        "API_PORT": str(port),
        "API_RELOAD": "true" if reload else "false"
    })
    
    # 启动uvicorn
    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn",
            "src.translation_agent.api.app:app",
            "--host", host,
            "--port", str(port),
            "--reload" if reload else "--no-reload",
            "--log-level", "info"
        ], env=env, check=True)
    except KeyboardInterrupt:
        print("\n🚫 服务器已停止")
    except subprocess.CalledProcessError as e:
        print("❌ 启动失败: {}".format(e))


def start_production_server(host="0.0.0.0", port=8000, workers=4):
    """启动生产服务器"""
    print("🏭 启动生产服务器...")
    print("   地址: http://{}:{}".format(host, port))
    print("   工作进程: {}".format(workers))
    print()
    
    # 设置环境变量
    env = os.environ.copy()
    env.update({
        "API_HOST": host,
        "API_PORT": str(port),
        "API_WORKERS": str(workers),
        "API_RELOAD": "false"
    })
    
    # 启动uvicorn
    try:
        subprocess.run([
            sys.executable, "-m", "uvicorn",
            "src.translation_agent.api.app:app",
            "--host", host,
            "--port", str(port),
            "--workers", str(workers),
            "--log-level", "warning"
        ], env=env, check=True)
    except KeyboardInterrupt:
        print("\n🚫 服务器已停止")
    except subprocess.CalledProcessError as e:
        print("❌ 启动失败: {}".format(e))


def start_with_gunicorn(host="0.0.0.0", port=8000, workers=4):
    """使用Gunicorn启动（生产环境推荐）"""
    print("🦄 使用Gunicorn启动生产服务器...")
    print("   地址: http://{}:{}".format(host, port))
    print("   工作进程: {}".format(workers))
    print()
    
    try:
        # 检查gunicorn是否安装
        subprocess.run([sys.executable, "-c", "import gunicorn"], 
                      check=True, capture_output=True)
    except subprocess.CalledProcessError:
        print("❌ Gunicorn未安装")
        print("💡 请运行: pip install gunicorn")
        return
    
    # 启动gunicorn
    try:
        subprocess.run([
            sys.executable, "-m", "gunicorn",
            "src.translation_agent.api.app:app",
            "-w", str(workers),
            "-k", "uvicorn.workers.UvicornWorker",
            "-b", "{}:{}".format(host, port),
            "--log-level", "info"
        ], check=True)
    except KeyboardInterrupt:
        print("\n🚫 服务器已停止")
    except subprocess.CalledProcessError as e:
        print("❌ 启动失败: {}".format(e))


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="翻译智能体API服务启动器")
    parser.add_argument("--mode", choices=["dev", "prod", "gunicorn"], 
                       default="dev", help="启动模式")
    parser.add_argument("--host", default="127.0.0.1", 
                       help="绑定地址 (默认: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, 
                       help="端口号 (默认: 8000)")
    parser.add_argument("--workers", type=int, default=4, 
                       help="工作进程数 (生产模式默认: 4)")
    parser.add_argument("--no-reload", action="store_true", 
                       help="禁用自动重载 (开发模式)")
    parser.add_argument("--skip-checks", action="store_true",
                       help="跳过依赖和配置检查")
    
    args = parser.parse_args()
    
    print("🌍 Python翻译智能体 API服务启动器")
    print("=" * 50)
    
    # 检查依赖和配置
    if not args.skip_checks:
        if not check_dependencies():
            sys.exit(1)
        
        if not check_configuration():
            sys.exit(1)
        
        print()
    
    # 根据模式启动服务
    try:
        if args.mode == "dev":
            # 开发模式：在生产环境中将host改为0.0.0.0
            host = args.host if args.host != "127.0.0.1" else "127.0.0.1"
            start_development_server(
                host=host,
                port=args.port,
                reload=not args.no_reload
            )
        elif args.mode == "prod":
            start_production_server(
                host=args.host,
                port=args.port,
                workers=args.workers
            )
        elif args.mode == "gunicorn":
            start_with_gunicorn(
                host=args.host,
                port=args.port,
                workers=args.workers
            )
    except Exception as e:
        print("❌ 启动过程中发生错误: {}".format(e))
        sys.exit(1)


if __name__ == "__main__":
    main()