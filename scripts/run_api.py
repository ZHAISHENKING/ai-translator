#!/usr/bin/env python3
"""
翻译智能体API启动器
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(project_root, 'src'))

# 加载环境变量文件
env_file = Path(project_root) / '.env'
if env_file.exists():
    try:
        from dotenv import load_dotenv
        load_dotenv(env_file)
        print(f"✅ 已加载环境配置: {env_file}")
    except ImportError:
        print("⚠️ python-dotenv未安装，跳过环境变量加载")
    except Exception as e:
        print(f"⚠️ 加载环境变量失败: {e}")
else:
    print(f"⚠️ 未找到环境配置文件: {env_file}")

if __name__ == "__main__":
    from translation_agent.api.server import main
    main()