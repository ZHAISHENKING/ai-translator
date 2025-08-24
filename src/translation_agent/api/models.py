"""
Translation Agent API Data Models
=================================

FastAPI应用的数据模型定义，使用Pydantic进行数据验证和序列化
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict
from enum import Enum


class LanguageEnum(str, Enum):
    """支持的语言枚举"""
    ZH = "zh"
    EN = "en"
    AUTO = "auto"


class TranslationModeEnum(str, Enum):
    """翻译模式枚举"""
    BASIC = "basic"
    TRAVEL = "travel"
    SMART = "smart"


# ================================
# 请求模型 (Request Models)
# ================================

class TranslateRequest(BaseModel):
    """基础翻译请求模型"""
    model_config = ConfigDict(
        protected_namespaces=(),
        json_schema_extra={
            "example": {
                "text": "Hello, world!",
                "target_language": "zh"
            }
        }
    )
    
    text: str = Field(..., description="要翻译的文本", min_length=1, max_length=10000)
    target_language: Optional[LanguageEnum] = Field(None, description="目标语言，如果为空则自动检测")


class TravelTranslateRequest(BaseModel):
    """旅游翻译请求模型"""
    model_config = ConfigDict(
        protected_namespaces=(),
        json_schema_extra={
            "example": {
                "text": "故宫是明清两朝的皇家宫殿",
                "target_language": "en"
            }
        }
    )
    
    text: str = Field(..., description="要翻译的旅游相关文本", min_length=1, max_length=10000)
    target_language: Optional[LanguageEnum] = Field(None, description="目标语言")


class SmartTranslateRequest(BaseModel):
    """智能翻译请求模型"""
    model_config = ConfigDict(
        protected_namespaces=(),
        json_schema_extra={
            "example": {
                "text": "我想去长城旅游",
                "target_language": "en"
            }
        }
    )
    
    text: str = Field(..., description="要翻译的文本，系统将自动选择翻译模式", min_length=1, max_length=10000)
    target_language: Optional[LanguageEnum] = Field(None, description="目标语言")


class BatchTranslateRequest(BaseModel):
    """批量翻译请求模型"""
    model_config = ConfigDict(
        protected_namespaces=(),
        json_schema_extra={
            "example": {
                "texts": ["你好", "谢谢", "再见"],
                "target_language": "en",
                "use_travel_mode": False
            }
        }
    )
    
    texts: List[str] = Field(..., description="要翻译的文本列表", min_items=1, max_items=50)
    target_language: Optional[LanguageEnum] = Field(None, description="目标语言")
    use_travel_mode: bool = Field(False, description="是否强制使用旅游翻译模式")


class GenerateAttractionRequest(BaseModel):
    """生成景点介绍请求模型"""
    model_config = ConfigDict(
        protected_namespaces=(),
        json_schema_extra={
            "example": {
                "attraction_name": "天安门",
                "language": "en"
            }
        }
    )
    
    attraction_name: str = Field(..., description="景点名称", min_length=1, max_length=100)
    language: LanguageEnum = Field(LanguageEnum.EN, description="生成介绍的语言")


class SuggestAttractionsRequest(BaseModel):
    """景点推荐请求模型"""
    model_config = ConfigDict(
        protected_namespaces=(),
        json_schema_extra={
            "example": {
                "location": "北京",
                "language": "zh"
            }
        }
    )
    
    location: str = Field(..., description="地点名称", min_length=1, max_length=100)
    language: LanguageEnum = Field(LanguageEnum.ZH, description="返回语言")


# ================================
# 响应模型 (Response Models)
# ================================

class TranslationResponse(BaseModel):
    """翻译响应模型"""
    model_config = ConfigDict(
        protected_namespaces=(),
        json_schema_extra={
            "example": {
                "success": True,
                "original_text": "Hello, world!",
                "translated_text": "你好，世界！",
                "source_language": "en",
                "target_language": "zh",
                "ai_model_used": "qwen-turbo",
                "translation_type": "basic"
            }
        }
    )
    
    success: bool = Field(..., description="是否翻译成功")
    original_text: str = Field(..., description="原始文本")
    translated_text: Optional[str] = Field(None, description="翻译结果")
    source_language: Optional[str] = Field(None, description="检测到的源语言")
    target_language: Optional[str] = Field(None, description="目标语言")
    ai_model_used: Optional[str] = Field(None, description="使用的AI模型")
    is_travel_related: Optional[bool] = Field(None, description="是否为旅游相关内容")
    translation_type: Optional[str] = Field(None, description="翻译类型")
    error: Optional[str] = Field(None, description="错误信息")
    note: Optional[str] = Field(None, description="备注信息")


class BatchTranslationResponse(BaseModel):
    """批量翻译响应模型"""
    model_config = ConfigDict(
        protected_namespaces=(),
        json_schema_extra={
            "example": {
                "success": True,
                "results": [
                    {
                        "success": True,
                        "original_text": "你好",
                        "translated_text": "Hello",
                        "source_language": "zh",
                        "target_language": "en",
                        "ai_model_used": "qwen-turbo"
                    }
                ],
                "total_count": 1,
                "success_count": 1
            }
        }
    )
    
    success: bool = Field(..., description="整体是否成功")
    results: List[TranslationResponse] = Field(..., description="翻译结果列表")
    total_count: int = Field(..., description="总数量")
    success_count: int = Field(..., description="成功数量")


class AttractionResponse(BaseModel):
    """景点介绍响应模型"""
    model_config = ConfigDict(
        protected_namespaces=(),
        json_schema_extra={
            "example": {
                "success": True,
                "attraction_name": "天安门",
                "generated_description": "Tiananmen Square is located in the heart of Beijing...",
                "language": "en",
                "ai_model_used": "qwen-turbo"
            }
        }
    )
    
    success: bool = Field(..., description="是否生成成功")
    attraction_name: str = Field(..., description="景点名称")
    generated_description: Optional[str] = Field(None, description="生成的介绍")
    language: Optional[str] = Field(None, description="语言")
    ai_model_used: Optional[str] = Field(None, description="使用的AI模型")
    error: Optional[str] = Field(None, description="错误信息")


class SuggestionResponse(BaseModel):
    """景点推荐响应模型"""
    model_config = ConfigDict(
        protected_namespaces=(),
        json_schema_extra={
            "example": {
                "success": True,
                "location": "北京",
                "suggestions": "1. 故宫 - 明清皇家宫殿...",
                "language": "zh",
                "ai_model_used": "qwen-turbo"
            }
        }
    )
    
    success: bool = Field(..., description="是否推荐成功")
    location: str = Field(..., description="地点名称")
    suggestions: Optional[str] = Field(None, description="推荐内容")
    language: Optional[str] = Field(None, description="语言")
    ai_model_used: Optional[str] = Field(None, description="使用的AI模型")
    error: Optional[str] = Field(None, description="错误信息")


class SystemInfoResponse(BaseModel):
    """系统信息响应模型"""
    model_config = ConfigDict(
        protected_namespaces=(),
        json_schema_extra={
            "example": {
                "agent_version": "1.1.0",
                "available_models": ["qwen-turbo", "claude-3-haiku"],
                "supported_languages": ["zh", "en"],
                "features": ["基础翻译", "旅游翻译", "智能翻译"]
            }
        }
    )
    
    agent_version: str = Field(..., description="智能体版本")
    environment: Optional[str] = Field(None, description="运行环境")
    debug_mode: bool = Field(False, description="是否为调试模式")
    available_models: List[str] = Field(..., description="可用模型列表")
    supported_languages: List[str] = Field(..., description="支持的语言")
    features: List[str] = Field(..., description="功能列表")
    translation_modes: List[str] = Field(..., description="翻译模式")
    api_status: Optional[Dict[str, Any]] = Field(None, description="API状态")


class HealthResponse(BaseModel):
    """健康检查响应模型"""
    model_config = ConfigDict(
        protected_namespaces=(),
        json_schema_extra={
            "example": {
                "status": "healthy",
                "message": "所有服务正常运行",
                "timestamp": "2024-01-01T00:00:00"
            }
        }
    )
    
    status: str = Field(..., description="健康状态", pattern="^(healthy|unhealthy|degraded)$")
    message: str = Field(..., description="状态描述")
    available_models: Optional[int] = Field(None, description="可用模型数量")
    timestamp: str = Field(..., description="检查时间戳")


class ErrorResponse(BaseModel):
    """错误响应模型"""
    model_config = ConfigDict(
        protected_namespaces=(),
        json_schema_extra={
            "example": {
                "success": False,
                "error": "翻译失败",
                "error_code": "TRANSLATION_ERROR",
                "details": {"reason": "模型不可用"}
            }
        }
    )
    
    success: bool = Field(False, description="是否成功")
    error: str = Field(..., description="错误信息")
    error_code: str = Field(..., description="错误代码")
    details: Optional[Dict[str, Any]] = Field(None, description="错误详情")


# ================================
# 其他辅助模型
# ================================

class ModelInfo(BaseModel):
    """模型信息"""
    name: str = Field(..., description="模型名称")
    provider: str = Field(..., description="提供商")
    available: bool = Field(..., description="是否可用")
    priority: int = Field(..., description="优先级")


class LanguageInfo(BaseModel):
    """语言信息"""
    code: str = Field(..., description="语言代码")
    name: str = Field(..., description="语言名称")
    native_name: str = Field(..., description="本地名称")


class APIMetrics(BaseModel):
    """API指标"""
    total_requests: int = Field(0, description="总请求数")
    successful_requests: int = Field(0, description="成功请求数")
    failed_requests: int = Field(0, description="失败请求数")
    average_response_time: float = Field(0.0, description="平均响应时间(ms)")
    uptime: str = Field("", description="运行时间")


class ConfigStatus(BaseModel):
    """配置状态"""
    model_config = ConfigDict(
        protected_namespaces=(),
        json_schema_extra={
            "example": {
                "api_keys_configured": 2,
                "models_available": 3,
                "log_level": "INFO",
                "debug_mode": False
            }
        }
    )
    
    api_keys_configured: int = Field(..., description="已配置的API密钥数量")
    models_available: int = Field(..., description="可用模型数量")
    log_level: str = Field(..., description="日志级别")
    debug_mode: bool = Field(..., description="是否为调试模式")
    environment: str = Field(..., description="运行环境")