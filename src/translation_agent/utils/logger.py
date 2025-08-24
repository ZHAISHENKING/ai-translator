"""
日志管理模块
提供统一的日志配置和管理
"""

import os
import sys
import logging
import logging.handlers
from typing import Optional, Dict, Any
from pathlib import Path

from .config import get_config


def setup_logging(
    level: Optional[str] = None,
    log_file: Optional[str] = None,
    log_format: Optional[str] = None,
    max_file_size: int = 10 * 1024 * 1024,  # 10MB
    backup_count: int = 5
) -> logging.Logger:
    """
    设置应用日志配置
    
    Args:
        level: 日志级别
        log_file: 日志文件路径
        log_format: 日志格式
        max_file_size: 日志文件最大大小（字节）
        backup_count: 保留的日志文件备份数量
    
    Returns:
        配置好的根日志器
    """
    config = get_config()
    
    # 确定日志级别
    if level is None:
        level = config.get("log_level", "INFO")
    
    # 确定日志文件
    if log_file is None:
        log_file = config.get("log_file")
    
    # 设置日志格式
    if log_format is None:
        if config.is_debug():
            log_format = "[%(asctime)s] %(levelname)s in %(name)s (%(filename)s:%(lineno)d): %(message)s"
        else:
            log_format = "[%(asctime)s] %(levelname)s: %(message)s"
    
    # 获取根日志器
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, level.upper()))
    
    # 清除现有的处理器
    root_logger.handlers.clear()
    
    # 创建格式化器
    formatter = logging.Formatter(log_format)
    
    # 添加控制台处理器
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, level.upper()))
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # 添加文件处理器（如果指定了日志文件）
    if log_file:
        # 确保日志目录存在
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 使用轮转文件处理器
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=max_file_size,
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(getattr(logging, level.upper()))
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)
    
    return root_logger


def get_logger(name: str = None) -> logging.Logger:
    """
    获取指定名称的日志器
    
    Args:
        name: 日志器名称，如果为None则返回根日志器
    
    Returns:
        日志器实例
    """
    if name is None:
        return logging.getLogger()
    return logging.getLogger(name)


def configure_uvicorn_logging():
    """配置Uvicorn日志格式"""
    uvicorn_loggers = [
        "uvicorn",
        "uvicorn.error", 
        "uvicorn.access"
    ]
    
    config = get_config()
    level = config.get("log_level", "INFO")
    
    for logger_name in uvicorn_loggers:
        logger = logging.getLogger(logger_name)
        logger.setLevel(getattr(logging, level.upper()))
        
        # 清除现有处理器以避免重复日志
        logger.handlers.clear()
        logger.propagate = True


def log_function_call(func):
    """
    装饰器：记录函数调用
    
    Usage:
        @log_function_call
        def my_function():
            pass
    """
    def wrapper(*args, **kwargs):
        logger = get_logger(func.__module__)
        logger.debug("调用函数: {}".format(func.__name__))
        try:
            result = func(*args, **kwargs)
            logger.debug("函数 {} 执行成功".format(func.__name__))
            return result
        except Exception as e:
            logger.error("函数 {} 执行失败: {}".format(func.__name__, e))
            raise
    return wrapper


def log_api_request(request_info: Dict[str, Any]):
    """记录API请求信息"""
    logger = get_logger("api")
    logger.info("API请求: {} {} - {}".format(
        request_info.get("method", "UNKNOWN"),
        request_info.get("path", "/"),
        request_info.get("client_ip", "unknown")
    ))


def log_api_response(response_info: Dict[str, Any]):
    """记录API响应信息"""
    logger = get_logger("api")
    logger.info("API响应: {} - 耗时: {}ms".format(
        response_info.get("status_code", 0),
        response_info.get("duration_ms", 0)
    ))


def log_model_call(model_name: str, success: bool, duration_ms: float = None):
    """记录模型调用信息"""
    logger = get_logger("model")
    status = "成功" if success else "失败"
    duration_info = " - 耗时: {}ms".format(duration_ms) if duration_ms else ""
    logger.info("模型调用 {}: {}{}".format(model_name, status, duration_info))


class StructuredLogger:
    """结构化日志器，用于记录结构化数据"""
    
    def __init__(self, name: str):
        self.logger = get_logger(name)
    
    def log_structured(self, level: str, event: str, **kwargs):
        """记录结构化日志"""
        log_data = {"event": event}
        log_data.update(kwargs)
        
        # 格式化为可读的字符串
        log_message = "事件: {}".format(event)
        if kwargs:
            details = ", ".join(["{}={}".format(k, v) for k, v in kwargs.items()])
            log_message += " - {}".format(details)
        
        getattr(self.logger, level.lower())(log_message)
    
    def info(self, event: str, **kwargs):
        """记录信息级别的结构化日志"""
        self.log_structured("INFO", event, **kwargs)
    
    def warning(self, event: str, **kwargs):
        """记录警告级别的结构化日志"""
        self.log_structured("WARNING", event, **kwargs)
    
    def error(self, event: str, **kwargs):
        """记录错误级别的结构化日志"""
        self.log_structured("ERROR", event, **kwargs)
    
    def debug(self, event: str, **kwargs):
        """记录调试级别的结构化日志"""
        self.log_structured("DEBUG", event, **kwargs)