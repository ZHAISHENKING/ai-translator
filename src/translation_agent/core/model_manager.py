"""
大模型配置和管理模块
支持OpenAI、Anthropic和通义千问模型的自动选择和故障转移
"""

import os
import logging
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from enum import Enum
import openai
import anthropic
import dashscope

from ..utils.config import get_config
from .exceptions import ModelNotFoundError, APIKeyError, NetworkError, ServiceUnavailableError

logger = logging.getLogger(__name__)


class ModelProvider(Enum):
    """模型提供商枚举"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    QWEN = "qwen"


@dataclass
class ModelConfig:
    """模型配置类"""
    name: str
    provider: ModelProvider
    max_tokens: int = 4000
    temperature: float = 0.3
    available: bool = True
    priority: int = 1  # 优先级，数字越小优先级越高


class ModelManager:
    """模型管理器，负责模型选择和故障转移"""
    
    def __init__(self, config: dict = None):
        self.config = config or get_config()
        self.openai_client = None
        self.anthropic_client = None
        self.qwen_client = None
        self.models = self._initialize_models()
        self._setup_clients()
    
    def _initialize_models(self) -> List[ModelConfig]:
        """初始化可用模型列表"""
        return [
            # 通义千问模型（优先使用）
            ModelConfig(
                name="qwen-turbo",
                provider=ModelProvider.QWEN,
                max_tokens=6000,
                temperature=0.3,
                priority=1
            ),
            ModelConfig(
                name="qwen-plus", 
                provider=ModelProvider.QWEN,
                max_tokens=8000,
                temperature=0.3,
                priority=2
            ),
            ModelConfig(
                name="qwen-max",
                provider=ModelProvider.QWEN,
                max_tokens=8000,
                temperature=0.3,
                priority=3
            ),
            # Anthropic模型（备用）
            ModelConfig(
                name="claude-3-haiku-20240307",
                provider=ModelProvider.ANTHROPIC,
                max_tokens=4000,
                temperature=0.3,
                priority=4
            ),
            ModelConfig(
                name="claude-3-sonnet-20240229",
                provider=ModelProvider.ANTHROPIC,
                max_tokens=4000,
                temperature=0.3,
                priority=5
            )
        ]
    
    def _setup_clients(self):
        """设置API客户端"""
        # 设置通义千问客户端
        qwen_api_key = self.config.get("dashscope_api_key")
        
        if qwen_api_key and qwen_api_key != "your_dashscope_api_key_here":
            try:
                dashscope.api_key = qwen_api_key
                self.qwen_client = True
                logger.info("通义千问客户端初始化成功")
            except Exception as e:
                logger.error("通义千问客户端初始化失败: {}".format(e))
                self._disable_qwen_models()
        else:
            logger.warning("未找到通义千问API密钥")
            self._disable_qwen_models()
        
        # 设置Anthropic客户端
        anthropic_api_key = self.config.get("anthropic_api_key")
        
        if anthropic_api_key and anthropic_api_key != "your_anthropic_api_key_here":
            try:
                self.anthropic_client = anthropic.Anthropic(
                    api_key=anthropic_api_key
                )
                logger.info("Anthropic客户端初始化成功")
            except Exception as e:
                logger.error("Anthropic客户端初始化失败: {}".format(e))
                self._disable_anthropic_models()
        else:
            logger.warning("未找到Anthropic API密钥")
            self._disable_anthropic_models()
    
    def _disable_qwen_models(self):
        """禁用通义千问模型"""
        for model in self.models:
            if model.provider == ModelProvider.QWEN:
                model.available = False
    
    def _disable_anthropic_models(self):
        """禁用Anthropic模型"""
        for model in self.models:
            if model.provider == ModelProvider.ANTHROPIC:
                model.available = False
    
    def get_available_models(self) -> List[ModelConfig]:
        """获取可用模型列表"""
        return [model for model in self.models if model.available]
    
    def get_best_model(self, task_type: str = "general") -> ModelConfig:
        """
        根据任务类型选择最佳模型
        
        Args:
            task_type: 任务类型 ("general", "travel", "professional")
        
        Returns:
            最佳模型配置
            
        Raises:
            ModelNotFoundError: 当没有可用模型时
        """
        available_models = self.get_available_models()
        
        if not available_models:
            raise ModelNotFoundError("No available models found")
        
        # 根据任务类型调整优先级
        task_preferences = {
            "travel": ["qwen-max", "qwen-plus", "claude-3-sonnet-20240229", "qwen-turbo", "claude-3-haiku-20240307"],
            "professional": ["qwen-max", "claude-3-sonnet-20240229", "qwen-plus", "qwen-turbo", "claude-3-haiku-20240307"],
            "general": ["qwen-turbo", "qwen-plus", "claude-3-haiku-20240307", "qwen-max", "claude-3-sonnet-20240229"]
        }
        
        preferred_order = task_preferences.get(task_type, task_preferences["general"])
        
        # 按优先级查找可用模型
        for model_name in preferred_order:
            for model in available_models:
                if model.name == model_name:
                    logger.info("选择模型: {} (任务类型: {})".format(model.name, task_type))
                    return model
        
        # 如果没有匹配的首选模型，按优先级返回第一个可用模型
        available_models.sort(key=lambda m: m.priority)
        logger.info("使用备用模型: {}".format(available_models[0].name))
        return available_models[0]
    
    def call_model(self, model: ModelConfig, messages: List[Dict[str, str]], **kwargs) -> str:
        """
        调用指定模型
        
        Args:
            model: 模型配置
            messages: 消息列表
            **kwargs: 额外参数
        
        Returns:
            模型响应文本
            
        Raises:
            ServiceUnavailableError: 当服务不可用时
            NetworkError: 当网络连接失败时
        """
        try:
            if model.provider == ModelProvider.QWEN:
                return self._call_qwen(model, messages, **kwargs)
            elif model.provider == ModelProvider.ANTHROPIC:
                return self._call_anthropic(model, messages, **kwargs)
            else:
                raise ServiceUnavailableError(
                    service=model.provider.value,
                    message="Unsupported model provider: {}".format(model.provider)
                )
        except Exception as e:
            if isinstance(e, (ServiceUnavailableError, NetworkError)):
                raise
            logger.error("调用模型 {} 失败: {}".format(model.name, e))
            raise ServiceUnavailableError(
                service=model.name,
                message="Model call failed: {}".format(str(e))
            )
    
    def _call_qwen(self, model: ModelConfig, messages: List[Dict[str, str]], **kwargs) -> str:
        """调用通义千问模型"""
        if not self.qwen_client:
            raise APIKeyError("qwen", {"message": "Qwen client not initialized"})
        
        try:
            # 转换消息格式
            qwen_messages = []
            for msg in messages:
                qwen_messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
            
            response = dashscope.Generation.call(
                model=model.name,
                messages=qwen_messages,
                max_tokens=kwargs.get('max_tokens', model.max_tokens),
                temperature=kwargs.get('temperature', model.temperature),
                result_format='message'
            )
            
            if response.status_code == 200:
                return response.output.choices[0].message.content
            else:
                raise NetworkError(
                    message="Qwen API call failed: {}".format(response.message),
                    status_code=response.status_code
                )
        except Exception as e:
            if isinstance(e, (NetworkError, APIKeyError)):
                raise
            raise NetworkError("Qwen API call failed: {}".format(str(e)))
    
    def _call_anthropic(self, model: ModelConfig, messages: List[Dict[str, str]], **kwargs) -> str:
        """调用Anthropic模型"""
        if not self.anthropic_client:
            raise APIKeyError("anthropic", {"message": "Anthropic client not initialized"})
        
        try:
            # 转换消息格式
            anthropic_messages = []
            system_content = None
            
            for msg in messages:
                if msg["role"] == "system":
                    system_content = msg["content"]
                else:
                    anthropic_messages.append({
                        "role": msg["role"],
                        "content": msg["content"]
                    })
            
            response = self.anthropic_client.messages.create(
                model=model.name,
                messages=anthropic_messages,
                max_tokens=kwargs.get('max_tokens', model.max_tokens),
                temperature=kwargs.get('temperature', model.temperature),
                system=system_content
            )
            return response.content[0].text
        except Exception as e:
            if isinstance(e, APIKeyError):
                raise
            raise NetworkError("Anthropic API call failed: {}".format(str(e)))
    
    def test_model_availability(self, model: ModelConfig) -> bool:
        """测试模型可用性"""
        try:
            test_messages = [
                {"role": "user", "content": "Hello"}
            ]
            response = self.call_model(model, test_messages, max_tokens=10)
            return response is not None and len(response.strip()) > 0
        except Exception as e:
            logger.warning("模型 {} 不可用: {}".format(model.name, e))
            return False
    
    def get_model_info(self) -> Dict[str, Any]:
        """获取模型管理器信息"""
        available_models = self.get_available_models()
        return {
            "total_models": len(self.models),
            "available_models": [model.name for model in available_models],
            "providers": list(set([model.provider.value for model in available_models])),
            "qwen_client_status": bool(self.qwen_client),
            "anthropic_client_status": bool(self.anthropic_client)
        }