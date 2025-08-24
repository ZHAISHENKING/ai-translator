"""
数据验证工具模块
提供各种数据验证功能
"""

import re
from typing import Optional, List, Dict, Any

from .config import get_config
from ..core.exceptions import ValidationError


# 支持的语言代码
SUPPORTED_LANGUAGES = {
    "zh": "中文",
    "en": "英文",
    "auto": "自动检测"
}

# 翻译模式
SUPPORTED_MODES = {
    "basic": "基础翻译",
    "travel": "旅游翻译", 
    "smart": "智能翻译"
}


def validate_language(language: str) -> str:
    """
    验证语言代码
    
    Args:
        language: 语言代码
        
    Returns:
        验证后的语言代码
        
    Raises:
        ValidationError: 当语言代码无效时
    """
    if not language:
        raise ValidationError("language", language, "语言代码不能为空")
    
    language = language.lower().strip()
    
    if language not in SUPPORTED_LANGUAGES:
        raise ValidationError(
            "language", 
            language, 
            "不支持的语言代码，支持的语言: {}".format(", ".join(SUPPORTED_LANGUAGES.keys()))
        )
    
    return language


def validate_text(text: str, max_length: int = 10000, min_length: int = 1) -> str:
    """
    验证输入文本
    
    Args:
        text: 输入文本
        max_length: 最大长度
        min_length: 最小长度
        
    Returns:
        验证后的文本
        
    Raises:
        ValidationError: 当文本无效时
    """
    if not text:
        raise ValidationError("text", text, "文本不能为空")
    
    if not isinstance(text, str):
        raise ValidationError("text", str(type(text)), "文本必须是字符串类型")
    
    text = text.strip()
    
    if len(text) < min_length:
        raise ValidationError("text", text, "文本长度不能少于{}个字符".format(min_length))
    
    if len(text) > max_length:
        raise ValidationError("text", text, "文本长度不能超过{}个字符".format(max_length))
    
    return text


def validate_translation_mode(mode: str) -> str:
    """
    验证翻译模式
    
    Args:
        mode: 翻译模式
        
    Returns:
        验证后的翻译模式
        
    Raises:
        ValidationError: 当翻译模式无效时
    """
    if not mode:
        raise ValidationError("mode", mode, "翻译模式不能为空")
    
    mode = mode.lower().strip()
    
    if mode not in SUPPORTED_MODES:
        raise ValidationError(
            "mode",
            mode,
            "不支持的翻译模式，支持的模式: {}".format(", ".join(SUPPORTED_MODES.keys()))
        )
    
    return mode


def validate_batch_texts(texts: List[str], max_count: int = 50) -> List[str]:
    """
    验证批量文本
    
    Args:
        texts: 文本列表
        max_count: 最大数量
        
    Returns:
        验证后的文本列表
        
    Raises:
        ValidationError: 当文本列表无效时
    """
    if not texts:
        raise ValidationError("texts", "[]", "文本列表不能为空")
    
    if not isinstance(texts, list):
        raise ValidationError("texts", str(type(texts)), "texts必须是列表类型")
    
    if len(texts) > max_count:
        raise ValidationError("texts", str(len(texts)), "批量翻译最多支持{}个文本".format(max_count))
    
    validated_texts = []
    for i, text in enumerate(texts):
        try:
            validated_text = validate_text(text)
            validated_texts.append(validated_text)
        except ValidationError as e:
            raise ValidationError(
                "texts[{}]".format(i),
                text,
                "第{}个文本无效: {}".format(i + 1, e.message)
            )
    
    return validated_texts


def validate_api_key(api_key: str, provider: str) -> str:
    """
    验证API密钥格式
    
    Args:
        api_key: API密钥
        provider: 提供商名称
        
    Returns:
        验证后的API密钥
        
    Raises:
        ValidationError: 当API密钥无效时
    """
    if not api_key:
        raise ValidationError("api_key", api_key, "API密钥不能为空")
    
    if not isinstance(api_key, str):
        raise ValidationError("api_key", str(type(api_key)), "API密钥必须是字符串类型")
    
    api_key = api_key.strip()
    
    # 检查是否是占位符
    placeholder_patterns = [
        "your_.*_api_key_here",
        "sk-.*placeholder.*",
        ".*example.*"
    ]
    
    for pattern in placeholder_patterns:
        if re.match(pattern, api_key, re.IGNORECASE):
            raise ValidationError(
                "api_key",
                api_key,
                "API密钥似乎是占位符，请配置真实的{}密钥".format(provider)
            )
    
    # 基本格式验证
    if provider.lower() == "openai":
        if not api_key.startswith("sk-"):
            raise ValidationError("api_key", api_key, "OpenAI API密钥应该以'sk-'开头")
        if len(api_key) < 20:
            raise ValidationError("api_key", api_key, "OpenAI API密钥长度太短")
    
    elif provider.lower() == "anthropic":
        if not api_key.startswith("sk-ant-"):
            raise ValidationError("api_key", api_key, "Anthropic API密钥应该以'sk-ant-'开头")
        if len(api_key) < 30:
            raise ValidationError("api_key", api_key, "Anthropic API密钥长度太短")
    
    elif provider.lower() in ["dashscope", "qwen"]:
        if len(api_key) < 10:
            raise ValidationError("api_key", api_key, "DashScope API密钥长度太短")
    
    return api_key


def validate_port(port: Any) -> int:
    """
    验证端口号
    
    Args:
        port: 端口号
        
    Returns:
        验证后的端口号
        
    Raises:
        ValidationError: 当端口号无效时
    """
    try:
        port = int(port)
    except (ValueError, TypeError):
        raise ValidationError("port", str(port), "端口号必须是整数")
    
    if port < 1 or port > 65535:
        raise ValidationError("port", str(port), "端口号必须在1-65535之间")
    
    return port


def validate_workers(workers: Any) -> int:
    """
    验证工作进程数
    
    Args:
        workers: 工作进程数
        
    Returns:
        验证后的工作进程数
        
    Raises:
        ValidationError: 当工作进程数无效时
    """
    try:
        workers = int(workers)
    except (ValueError, TypeError):
        raise ValidationError("workers", str(workers), "工作进程数必须是整数")
    
    if workers < 1:
        raise ValidationError("workers", str(workers), "工作进程数必须大于0")
    
    if workers > 20:
        raise ValidationError("workers", str(workers), "工作进程数不建议超过20")
    
    return workers


def validate_config(config_dict: Dict[str, Any]) -> Dict[str, str]:
    """
    验证配置字典
    
    Args:
        config_dict: 配置字典
        
    Returns:
        验证错误字典
    """
    errors = {}
    
    # 验证API密钥
    api_keys = [
        ("dashscope_api_key", "DashScope"),
        ("anthropic_api_key", "Anthropic"),
        ("openai_api_key", "OpenAI")
    ]
    
    valid_keys = 0
    for key, provider in api_keys:
        if key in config_dict and config_dict[key]:
            try:
                validate_api_key(config_dict[key], provider)
                valid_keys += 1
            except ValidationError as e:
                errors[key] = e.message
    
    if valid_keys == 0:
        errors["api_keys"] = "至少需要配置一个有效的API密钥"
    
    # 验证端口
    if "api_port" in config_dict:
        try:
            validate_port(config_dict["api_port"])
        except ValidationError as e:
            errors["api_port"] = e.message
    
    # 验证工作进程数
    if "api_workers" in config_dict:
        try:
            validate_workers(config_dict["api_workers"])
        except ValidationError as e:
            errors["api_workers"] = e.message
    
    return errors


def sanitize_text(text: str) -> str:
    """
    清理文本，移除潜在的有害内容
    
    Args:
        text: 输入文本
        
    Returns:
        清理后的文本
    """
    if not text:
        return ""
    
    # 移除控制字符（保留换行符和制表符）
    text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', text)
    
    # 限制连续的换行符
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # 移除首尾空白
    text = text.strip()
    
    return text


def is_valid_url(url: str) -> bool:
    """
    验证URL格式
    
    Args:
        url: URL字符串
        
    Returns:
        是否为有效URL
    """
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    
    return url_pattern.match(url) is not None