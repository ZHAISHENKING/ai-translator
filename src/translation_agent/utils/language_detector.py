"""
语言检测工具模块
提供智能语言识别功能
"""

import re
import logging
from typing import Optional, Dict, Tuple

logger = logging.getLogger(__name__)


def detect_language(text: str) -> str:
    """
    检测文本语言
    
    Args:
        text: 输入文本
        
    Returns:
        检测到的语言代码 ('zh', 'en', 'auto')
    """
    if not text or not text.strip():
        return "auto"
    
    text = text.strip()
    
    # 尝试使用langdetect库（如果可用）
    try:
        import langdetect
        detected = langdetect.detect(text)
        
        # 映射到支持的语言
        if detected == "zh-cn" or detected == "zh":
            return "zh"
        elif detected == "en":
            return "en"
        else:
            # 对于其他语言，使用规则检测
            return _rule_based_detection(text)
    except ImportError:
        logger.debug("langdetect库未安装，使用规则检测")
        return _rule_based_detection(text)
    except Exception as e:
        logger.warning("语言检测失败，使用规则检测: {}".format(e))
        return _rule_based_detection(text)


def _rule_based_detection(text: str) -> str:
    """
    基于规则的语言检测
    
    Args:
        text: 输入文本
        
    Returns:
        检测到的语言代码
    """
    # 中文字符模式
    chinese_pattern = re.compile(r'[\u4e00-\u9fff\u3400-\u4dbf\u20000-\u2a6df\u2a700-\u2b73f\u2b740-\u2b81f\u2b820-\u2ceaf\uf900-\ufaff\u3300-\u33ff\ufe30-\ufe4f\uf900-\ufaff\u2f800-\u2fa1f]')
    
    # 英文字符模式
    english_pattern = re.compile(r'[a-zA-Z]')
    
    # 统计字符
    chinese_chars = len(chinese_pattern.findall(text))
    english_chars = len(english_pattern.findall(text))
    total_chars = len(text)
    
    # 计算比例
    chinese_ratio = chinese_chars / total_chars if total_chars > 0 else 0
    english_ratio = english_chars / total_chars if total_chars > 0 else 0
    
    # 检测逻辑
    if chinese_ratio > 0.3:  # 30%以上中文字符
        return "zh"
    elif english_ratio > 0.5:  # 50%以上英文字符
        return "en"
    elif chinese_chars > english_chars:
        return "zh"
    elif english_chars > chinese_chars:
        return "en"
    else:
        return "auto"


def determine_target_language(source_text: str, specified_target: Optional[str] = None) -> str:
    """
    确定目标语言
    
    Args:
        source_text: 源文本
        specified_target: 指定的目标语言
        
    Returns:
        目标语言代码
    """
    # 如果明确指定了目标语言
    if specified_target and specified_target != "auto":
        return specified_target
    
    # 检测源语言并自动确定目标语言
    source_lang = detect_language(source_text)
    
    if source_lang == "zh":
        return "en"  # 中文翻译为英文
    elif source_lang == "en":
        return "zh"  # 英文翻译为中文
    else:
        # 如果检测不出来，默认翻译为英文
        return "en"


def get_language_confidence(text: str) -> Dict[str, float]:
    """
    获取语言检测的置信度
    
    Args:
        text: 输入文本
        
    Returns:
        各语言的置信度字典
    """
    if not text or not text.strip():
        return {"zh": 0.0, "en": 0.0, "other": 0.0}
    
    text = text.strip()
    
    # 使用langdetect库获取详细信息（如果可用）
    try:
        import langdetect
        from langdetect.lang_detect_exception import LangDetectException
        
        try:
            probabilities = langdetect.detect_langs(text)
            confidence = {"zh": 0.0, "en": 0.0, "other": 0.0}
            
            for prob in probabilities:
                if prob.lang in ["zh-cn", "zh"]:
                    confidence["zh"] = prob.prob
                elif prob.lang == "en":
                    confidence["en"] = prob.prob
                else:
                    confidence["other"] += prob.prob
            
            return confidence
        except LangDetectException:
            return _rule_based_confidence(text)
    except ImportError:
        return _rule_based_confidence(text)


def _rule_based_confidence(text: str) -> Dict[str, float]:
    """
    基于规则的置信度计算
    
    Args:
        text: 输入文本
        
    Returns:
        置信度字典
    """
    # 中文字符模式
    chinese_pattern = re.compile(r'[\u4e00-\u9fff\u3400-\u4dbf\u20000-\u2a6df\u2a700-\u2b73f\u2b740-\u2b81f\u2b820-\u2ceaf\uf900-\ufaff\u3300-\u33ff\ufe30-\ufe4f\uf900-\ufaff\u2f800-\u2fa1f]')
    
    # 英文字符模式
    english_pattern = re.compile(r'[a-zA-Z]')
    
    # 统计字符
    chinese_chars = len(chinese_pattern.findall(text))
    english_chars = len(english_pattern.findall(text))
    total_chars = len(text)
    
    if total_chars == 0:
        return {"zh": 0.0, "en": 0.0, "other": 0.0}
    
    # 计算基础比例
    chinese_ratio = chinese_chars / total_chars
    english_ratio = english_chars / total_chars
    other_ratio = 1.0 - chinese_ratio - english_ratio
    
    # 调整置信度（增强明显特征）
    if chinese_ratio > 0.5:
        chinese_confidence = min(0.95, chinese_ratio + 0.2)
        english_confidence = max(0.05, english_ratio - 0.1)
        other_confidence = max(0.0, 1.0 - chinese_confidence - english_confidence)
    elif english_ratio > 0.7:
        english_confidence = min(0.95, english_ratio + 0.1)
        chinese_confidence = max(0.05, chinese_ratio - 0.05)
        other_confidence = max(0.0, 1.0 - chinese_confidence - english_confidence)
    else:
        chinese_confidence = chinese_ratio
        english_confidence = english_ratio
        other_confidence = other_ratio
    
    return {
        "zh": round(chinese_confidence, 3),
        "en": round(english_confidence, 3),
        "other": round(other_confidence, 3)
    }


def is_mixed_language(text: str, threshold: float = 0.3) -> bool:
    """
    检测是否为混合语言文本
    
    Args:
        text: 输入文本
        threshold: 判断混合语言的阈值
        
    Returns:
        是否为混合语言
    """
    confidence = get_language_confidence(text)
    
    # 如果两种主要语言的置信度都超过阈值，认为是混合语言
    return confidence["zh"] > threshold and confidence["en"] > threshold


def split_mixed_language_text(text: str) -> Tuple[str, str]:
    """
    分离混合语言文本
    
    Args:
        text: 混合语言文本
        
    Returns:
        (中文部分, 英文部分)
    """
    # 中文字符模式
    chinese_pattern = re.compile(r'[\u4e00-\u9fff\u3400-\u4dbf\u20000-\u2a6df\u2a700-\u2b73f\u2b740-\u2b81f\u2b820-\u2ceaf\uf900-\ufaff\u3300-\u33ff\ufe30-\ufe4f\uf900-\ufaff\u2f800-\u2fa1f\u3000-\u303f\uff00-\uffef]+')
    
    # 英文字符模式（包括标点符号）
    english_pattern = re.compile(r'[a-zA-Z\s.,!?;:\'"()\-]+')
    
    # 提取中文部分
    chinese_parts = chinese_pattern.findall(text)
    chinese_text = " ".join(chinese_parts).strip()
    
    # 提取英文部分
    english_parts = english_pattern.findall(text)
    english_text = " ".join(english_parts).strip()
    
    return chinese_text, english_text


def get_language_name(language_code: str) -> str:
    """
    获取语言的中文名称
    
    Args:
        language_code: 语言代码
        
    Returns:
        语言的中文名称
    """
    language_names = {
        "zh": "中文",
        "en": "英文",
        "auto": "自动检测",
        "zh-cn": "简体中文",
        "zh-tw": "繁体中文",
        "ja": "日文",
        "ko": "韩文",
        "fr": "法文",
        "de": "德文",
        "es": "西班牙文",
        "it": "意大利文",
        "pt": "葡萄牙文",
        "ru": "俄文",
        "ar": "阿拉伯文"
    }
    
    return language_names.get(language_code, language_code)


def is_travel_related_text(text: str) -> bool:
    """
    检测文本是否与旅游相关
    
    Args:
        text: 输入文本
        
    Returns:
        是否为旅游相关文本
    """
    # 旅游相关关键词
    travel_keywords = [
        # 中文关键词
        "旅游", "景点", "酒店", "机票", "签证", "导游", "攻略",
        "景区", "名胜", "古迹", "博物馆", "寺庙", "公园", "广场",
        "美食", "特产", "购物", "民俗", "文化", "历史", "建筑",
        "交通", "地铁", "公交", "出租车", "租车", "自驾",
        "住宿", "民宿", "青旅", "度假村", "温泉", "海滩",
        
        # 英文关键词
        "travel", "tourism", "tourist", "sightseeing", "attraction",
        "hotel", "flight", "visa", "guide", "itinerary",
        "museum", "temple", "park", "square", "monument",
        "restaurant", "cuisine", "shopping", "culture", "history",
        "transportation", "subway", "bus", "taxi", "car rental",
        "accommodation", "hostel", "resort", "beach", "spa"
    ]
    
    text_lower = text.lower()
    
    # 检查是否包含旅游关键词
    for keyword in travel_keywords:
        if keyword in text_lower:
            return True
    
    return False