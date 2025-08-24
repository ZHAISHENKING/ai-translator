"""
Translation Agent Exception Definitions
=======================================

定义翻译代理的异常类层次结构
"""


class TranslationError(Exception):
    """翻译相关异常的基类"""
    
    def __init__(self, message: str, error_code: str = None, details: dict = None):
        super().__init__(message)
        self.message = message
        self.error_code = error_code or "TRANSLATION_ERROR"
        self.details = details or {}
    
    def to_dict(self) -> dict:
        """转换为字典格式"""
        return {
            "error": self.message,
            "error_code": self.error_code,
            "details": self.details
        }


class ModelNotFoundError(TranslationError):
    """模型未找到异常"""
    
    def __init__(self, model_name: str, details: dict = None):
        message = "Model '{}' not found or not available".format(model_name)
        super().__init__(message, "MODEL_NOT_FOUND", details)
        self.model_name = model_name


class ConfigurationError(TranslationError):
    """配置错误异常"""
    
    def __init__(self, message: str, config_key: str = None, details: dict = None):
        super().__init__(message, "CONFIGURATION_ERROR", details)
        self.config_key = config_key


class APIKeyError(ConfigurationError):
    """API密钥错误异常"""
    
    def __init__(self, provider: str, details: dict = None):
        message = "Invalid or missing API key for provider: {}".format(provider)
        super().__init__(message, "API_KEY_ERROR", details)
        self.provider = provider


class ValidationError(TranslationError):
    """数据验证错误异常"""
    
    def __init__(self, field: str, value: str, message: str = None, details: dict = None):
        default_message = "Invalid value '{}' for field '{}'".format(value, field)
        actual_message = message or default_message
        super().__init__(actual_message, "VALIDATION_ERROR", details)
        self.field = field
        self.value = value


class NetworkError(TranslationError):
    """网络连接错误异常"""
    
    def __init__(self, message: str, status_code: int = None, details: dict = None):
        super().__init__(message, "NETWORK_ERROR", details)
        self.status_code = status_code


class RateLimitError(TranslationError):
    """速率限制错误异常"""
    
    def __init__(self, message: str = None, retry_after: int = None, details: dict = None):
        default_message = "Rate limit exceeded"
        actual_message = message or default_message
        super().__init__(actual_message, "RATE_LIMIT_ERROR", details)
        self.retry_after = retry_after


class ServiceUnavailableError(TranslationError):
    """服务不可用错误异常"""
    
    def __init__(self, service: str, message: str = None, details: dict = None):
        default_message = "Service '{}' is currently unavailable".format(service)
        actual_message = message or default_message
        super().__init__(actual_message, "SERVICE_UNAVAILABLE", details)
        self.service = service