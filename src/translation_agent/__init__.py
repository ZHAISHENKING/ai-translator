"""
Translation Agent - 智能翻译代理
==================================

一个功能强大的智能中英文翻译工具，专为旅行景点介绍和基础翻译场景而设计。
支持多种大语言模型，提供智能翻译模式选择和专业的旅游内容翻译。

主要功能:
- 智能语言识别与翻译
- 旅游专用翻译模式
- 多模型支持与故障转移
- REST API服务
- 命令行界面

作者: Translation Agent Team
版本: 1.1.0
许可: MIT License
"""

__version__ = "1.1.0"
__author__ = "Translation Agent Team"
__license__ = "MIT"

from .core.agent import TranslatorAgent
from .core.exceptions import TranslationError, ModelNotFoundError, ConfigurationError

__all__ = [
    "TranslatorAgent",
    "TranslationError", 
    "ModelNotFoundError",
    "ConfigurationError",
    "__version__",
    "__author__",
    "__license__"
]