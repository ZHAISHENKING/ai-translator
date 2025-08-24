#!/usr/bin/env python3
"""
Translation Agent API Server
============================

API服务器启动脚本，支持多种部署模式
"""

import os
import sys
import argparse
import logging
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "src"))

from translation_agent.api.app import create_app
from translation_agent.utils.config import init_config, get_config
from translation_agent.utils.logger import setup_logging


def setup_environment():
    """设置运行环境"""
    # 确保日志目录存在
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # 确保配置文件存在
    env_file = Path(".env")
    if not env_file.exists():
        env_example = Path(".env.example")
        if env_example.exists():
            env_file.write_text(env_example.read_text())
            print("⚠️  已创建.env文件，请配置API密钥")


def check_dependencies():
    """检查必要的依赖"""
    try:
        import fastapi
        import uvicorn
        import pydantic
        print("✅ 依赖检查通过")
        return True
    except ImportError as e:
        print("❌ 缺少依赖: {}".format(e))
        print("💡 请运行: pip install -e .[api]")
        return False


def start_development_server(host="127.0.0.1", port=8000, reload=True):
    """启动开发服务器"""
    print("🚀 启动开发服务器...")
    print("   地址: http://{}:{}".format(host, port))
    print("   API文档: http://{}:{}/docs".format(host, port))
    print("   ReDoc: http://{}:{}/redoc".format(host, port))
    print()
    
    import uvicorn
    
    # 创建应用
    app = create_app()
    
    # 启动服务器
    uvicorn.run(
        app,
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )


def start_production_server(host="0.0.0.0", port=8000, workers=4):
    """启动生产服务器"""
    print("🏭 启动生产服务器...")
    print("   地址: http://{}:{}".format(host, port))
    print("   工作进程: {}".format(workers))
    print()
    
    import uvicorn
    
    # 创建应用
    app = create_app()
    
    # 启动服务器
    uvicorn.run(
        app,
        host=host,
        port=port,
        workers=workers,
        log_level="warning"
    )


def start_with_gunicorn(host="0.0.0.0", port=8000, workers=4):
    """使用Gunicorn启动（推荐生产环境）"""
    print("🦄 使用Gunicorn启动生产服务器...")
    print("   地址: http://{}:{}".format(host, port))
    print("   工作进程: {}".format(workers))
    print()
    
    try:
        import gunicorn.app.base
        
        class GunicornApp(gunicorn.app.base.BaseApplication):
            def __init__(self, app, options=None):
                self.options = options or {}
                self.application = app
                super().__init__()
            
            def load_config(self):
                for key, value in self.options.items():
                    if key in self.cfg.settings and value is not None:
                        self.cfg.set(key.lower(), value)
            
            def load(self):
                return self.application
        
        # 创建应用
        app = create_app()
        
        # Gunicorn配置
        options = {
            'bind': '{}:{}'.format(host, port),
            'workers': workers,
            'worker_class': 'uvicorn.workers.UvicornWorker',
            'max_requests': 1000,
            'max_requests_jitter': 100,
            'timeout': 120,
            'keepalive': 5,
            'preload_app': True,
        }
        
        GunicornApp(app, options).run()
        
    except ImportError:
        print("❌ Gunicorn未安装")
        print("💡 请运行: pip install gunicorn")
        return False


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="Translation Agent API服务器")
    parser.add_argument("--mode", choices=["dev", "prod", "gunicorn"], 
                       default="dev", help="启动模式")
    parser.add_argument("--host", default="127.0.0.1", 
                       help="绑定地址")
    parser.add_argument("--port", type=int, default=8000, 
                       help="端口号")
    parser.add_argument("--workers", type=int, default=4, 
                       help="工作进程数（生产模式）")
    parser.add_argument("--no-reload", action="store_true", 
                       help="禁用自动重载（开发模式）")
    parser.add_argument("--config", help="配置文件路径")
    
    args = parser.parse_args()
    
    print("🌍 Translation Agent API Server")
    print("=" * 50)
    
    # 设置环境
    setup_environment()
    
    # 检查依赖
    if not check_dependencies():
        sys.exit(1)
    
    # 初始化配置
    try:
        if args.config:
            init_config(args.config)
        else:
            init_config()
            
        # 设置日志
        setup_logging()
        
    except Exception as e:
        print("❌ 配置初始化失败: {}".format(e))
        sys.exit(1)
    
    # 根据模式启动服务
    try:
        if args.mode == "dev":
            start_development_server(
                host=args.host,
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
    except KeyboardInterrupt:
        print("\n🚫 服务器已停止")
    except Exception as e:
        print("❌ 启动失败: {}".format(e))
        sys.exit(1)


if __name__ == "__main__":
    main()