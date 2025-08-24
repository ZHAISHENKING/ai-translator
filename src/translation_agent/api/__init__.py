"""
Translation Agent API Module
============================

FastAPI REST API模块，包含：
- FastAPI应用定义
- API路由
- 数据模型
- 中间件
- 异常处理
"""

from .app import create_app
from .models import *
from .routes import router

__all__ = [
    "create_app",
    "router"
]