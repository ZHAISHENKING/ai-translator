"""
配置管理模块
负责加载和管理应用配置
"""

import os
import logging
from typing import Dict, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class Config:
    """配置管理类"""
    
    def __init__(self, config_file: Optional[str] = None):
        self.config_file = config_file
        self._config = {}
        self._load_config()
    
    def _load_config(self):
        """加载配置"""
        # 加载环境变量
        self._load_environment_variables()
        
        # 如果指定了配置文件，加载配置文件
        if self.config_file and os.path.exists(self.config_file):
            self._load_config_file()
    
    def _load_environment_variables(self):
        """加载环境变量配置"""
        self._config.update({
            # API密钥
            "dashscope_api_key": os.getenv("DASHSCOPE_API_KEY"),
            "anthropic_api_key": os.getenv("ANTHROPIC_API_KEY"),
            "openai_api_key": os.getenv("OPENAI_API_KEY"),
            
            # 日志配置
            "log_level": os.getenv("LOG_LEVEL", "INFO"),
            "log_file": os.getenv("LOG_FILE"),
            
            # API服务配置
            "api_host": os.getenv("API_HOST", "127.0.0.1"),
            "api_port": int(os.getenv("API_PORT", "8000")),
            "api_workers": int(os.getenv("API_WORKERS", "4")),
            "api_reload": os.getenv("API_RELOAD", "false").lower() == "true",
            
            # 速率限制
            "rate_limit_per_minute": int(os.getenv("RATE_LIMIT_PER_MINUTE", "60")),
            
            # 其他配置
            "debug": os.getenv("DEBUG", "false").lower() == "true",
            "environment": os.getenv("ENVIRONMENT", "development"),
        })
    
    def _load_config_file(self):
        """加载配置文件（可扩展支持JSON/YAML等）"""
        try:
            # 这里可以根据需要扩展支持不同格式的配置文件
            # 暂时只处理.env文件格式
            if self.config_file.endswith('.env'):
                self._load_env_file()
        except Exception as e:
            logger.warning("加载配置文件失败: {}".format(e))
    
    def _load_env_file(self):
        """加载.env文件"""
        try:
            from dotenv import load_dotenv
            load_dotenv(self.config_file)
            logger.info("已加载配置文件: {}".format(self.config_file))
        except ImportError:
            logger.warning("python-dotenv未安装，跳过.env文件加载")
        except Exception as e:
            logger.error("加载.env文件失败: {}".format(e))
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值"""
        return self._config.get(key, default)
    
    def set(self, key: str, value: Any):
        """设置配置值"""
        self._config[key] = value
    
    def get_all(self) -> Dict[str, Any]:
        """获取所有配置"""
        return self._config.copy()
    
    def validate(self) -> Dict[str, str]:
        """验证配置，返回错误信息"""
        errors = {}
        
        # 检查API密钥
        api_keys = ["dashscope_api_key", "anthropic_api_key", "openai_api_key"]
        available_keys = [key for key in api_keys if self.get(key) and self.get(key) != "your_{}_here".format(key.replace("_api_key", ""))]
        
        if not available_keys:
            errors["api_keys"] = "至少需要配置一个API密钥"
        
        # 检查端口配置
        api_port = self.get("api_port")
        if not isinstance(api_port, int) or api_port < 1 or api_port > 65535:
            errors["api_port"] = "API端口必须是1-65535之间的整数"
        
        # 检查工作进程数
        api_workers = self.get("api_workers")
        if not isinstance(api_workers, int) or api_workers < 1:
            errors["api_workers"] = "工作进程数必须是正整数"
        
        return errors
    
    def is_production(self) -> bool:
        """检查是否为生产环境"""
        return self.get("environment", "").lower() in ["production", "prod"]
    
    def is_debug(self) -> bool:
        """检查是否开启调试模式"""
        return self.get("debug", False)


# 全局配置实例
_global_config: Optional[Config] = None


def init_config(config_file: Optional[str] = None) -> Config:
    """初始化全局配置"""
    global _global_config
    _global_config = Config(config_file)
    return _global_config


def get_config() -> Config:
    """获取全局配置实例"""
    global _global_config
    if _global_config is None:
        # 尝试找到项目根目录的.env文件
        project_root = Path(__file__).parent.parent.parent.parent
        env_file = project_root / ".env"
        
        if env_file.exists():
            _global_config = Config(str(env_file))
        else:
            _global_config = Config()
    
    return _global_config


def reset_config():
    """重置全局配置（主要用于测试）"""
    global _global_config
    _global_config = None