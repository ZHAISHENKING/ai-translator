"""
核心翻译功能模块
提供基础的中英文互译功能
"""

import logging
from typing import Optional, Dict, Any, List

from .model_manager import ModelManager, ModelConfig
from .exceptions import TranslationError, ModelNotFoundError, ValidationError
from ..utils.language_detector import detect_language, determine_target_language
from ..utils.validators import validate_text, validate_language
from ..utils.logger import get_logger

logger = get_logger(__name__)


class CoreTranslator:
    """核心翻译器类"""
    
    def __init__(self, model_manager: Optional[ModelManager] = None):
        self.model_manager = model_manager or ModelManager()
        self.max_retries = 3
        
        logger.info("核心翻译器初始化完成")
    
    def translate(self, text: str, target_language: Optional[str] = None) -> Dict[str, Any]:
        """
        翻译文本
        
        Args:
            text: 要翻译的文本
            target_language: 目标语言 ('zh' 或 'en')，如果为None则自动检测并翻译到另一种语言
        
        Returns:
            包含翻译结果的字典
            
        Raises:
            TranslationError: 翻译失败时
            ValidationError: 输入验证失败时
        """
        try:
            # 验证输入
            text = validate_text(text)
            if target_language:
                target_language = validate_language(target_language)
            
            # 检测源语言
            source_language = detect_language(text)
            
            # 确定目标语言
            final_target = determine_target_language(text, target_language)
            
            logger.debug("翻译请求: {} -> {}".format(source_language, final_target))
            
            # 如果源语言和目标语言相同，直接返回原文
            if source_language == final_target:
                return {
                    "success": True,
                    "original_text": text,
                    "source_language": source_language,
                    "target_language": final_target,
                    "translated_text": text,
                    "model_used": None,
                    "note": "源语言和目标语言相同，无需翻译"
                }
            
            # 选择合适的模型进行翻译
            try:
                model = self.model_manager.get_best_model("general")
            except ModelNotFoundError as e:
                logger.error("无可用模型: {}".format(e))
                return {
                    "success": False,
                    "error": "没有可用的翻译模型",
                    "original_text": text,
                    "source_language": source_language,
                    "target_language": final_target,
                    "translated_text": None
                }
            
            # 执行翻译
            translated_text = self._perform_translation(text, source_language, final_target, model)
            
            result = {
                "success": True,
                "original_text": text,
                "source_language": source_language,
                "target_language": final_target,
                "translated_text": translated_text,
                "model_used": model.name
            }
            
            logger.info("翻译完成: {} 字符".format(len(text)))
            return result
        
        except (ValidationError, TranslationError) as e:
            logger.error("翻译验证失败: {}".format(e))
            return {
                "success": False,
                "error": str(e),
                "original_text": text,
                "source_language": None,
                "target_language": target_language,
                "translated_text": None
            }
        except Exception as e:
            logger.error("翻译过程中发生未知错误: {}".format(e))
            return {
                "success": False,
                "error": "翻译失败: {}".format(str(e)),
                "original_text": text,
                "source_language": None,
                "target_language": target_language,
                "translated_text": None
            }
    
    def _perform_translation(self, text: str, source_lang: str, target_lang: str, model: ModelConfig) -> str:
        """
        执行实际的翻译操作，包含重试机制
        
        Args:
            text: 要翻译的文本
            source_lang: 源语言
            target_lang: 目标语言
            model: 使用的模型
        
        Returns:
            翻译结果
            
        Raises:
            TranslationError: 翻译失败时
        """
        # 构建翻译提示
        prompt = self._build_translation_prompt(text, source_lang, target_lang)
        
        # 构建消息
        messages = [
            {"role": "system", "content": "你是一个专业的翻译助手，能够提供准确、自然的中英文翻译。请只返回翻译结果，不要包含任何解释。"},
            {"role": "user", "content": prompt}
        ]
        
        # 尝试翻译，包含重试机制
        last_error = None
        
        for attempt in range(self.max_retries):
            try:
                logger.debug("翻译尝试 {}/{}".format(attempt + 1, self.max_retries))
                
                result = self.model_manager.call_model(model, messages)
                if result:
                    # 清理翻译结果
                    cleaned_result = self._clean_translation_result(result)
                    if cleaned_result:
                        logger.debug("翻译成功 (模型: {}, 尝试: {})".format(model.name, attempt + 1))
                        return cleaned_result
                
                logger.warning("翻译尝试 {} 返回空结果".format(attempt + 1))
                last_error = "翻译返回空结果"
            
            except Exception as e:
                logger.warning("翻译尝试 {} 失败: {}".format(attempt + 1, e))
                last_error = str(e)
                
                # 如果当前模型失败，尝试使用其他可用模型
                if attempt < self.max_retries - 1:
                    available_models = self.model_manager.get_available_models()
                    for alt_model in available_models:
                        if alt_model.name != model.name:
                            logger.info("尝试使用备用模型: {}".format(alt_model.name))
                            try:
                                result = self.model_manager.call_model(alt_model, messages)
                                if result:
                                    cleaned_result = self._clean_translation_result(result)
                                    if cleaned_result:
                                        logger.info("使用备用模型翻译成功: {}".format(alt_model.name))
                                        return cleaned_result
                            except Exception as alt_e:
                                logger.warning("备用模型 {} 也失败: {}".format(alt_model.name, alt_e))
                                continue
        
        # 所有尝试都失败
        error_msg = "所有翻译尝试都失败，最后错误: {}".format(last_error)
        logger.error(error_msg)
        raise TranslationError(error_msg, "TRANSLATION_FAILED")
    
    def _build_translation_prompt(self, text: str, source_lang: str, target_lang: str) -> str:
        """
        构建翻译提示词
        
        Args:
            text: 要翻译的文本
            source_lang: 源语言
            target_lang: 目标语言
        
        Returns:
            翻译提示词
        """
        if source_lang == 'zh' and target_lang == 'en':
            return """请将以下中文文本翻译成英文，要求翻译准确、自然、符合英文表达习惯：

{}

只返回翻译结果，不要包含任何解释或其他内容。""".format(text)
        
        elif source_lang == 'en' and target_lang == 'zh':
            return """请将以下英文文本翻译成中文，要求翻译准确、自然、符合中文表达习惯：

{}

只返回翻译结果，不要包含任何解释或其他内容。""".format(text)
        
        else:
            return """请将以下文本从{}翻译成{}：

{}

只返回翻译结果，不要包含任何解释或其他内容。""".format(source_lang, target_lang, text)
    
    def _clean_translation_result(self, result: str) -> str:
        """
        清理翻译结果，去除不必要的内容
        
        Args:
            result: 原始翻译结果
        
        Returns:
            清理后的翻译结果
        """
        if not result:
            return ""
        
        # 去除首尾空白
        cleaned = result.strip()
        
        # 去除可能的引号
        if len(cleaned) >= 2:
            if (cleaned.startswith('"') and cleaned.endswith('"')) or \
               (cleaned.startswith("'") and cleaned.endswith("'")):
                cleaned = cleaned[1:-1].strip()
        
        # 去除可能的解释性前缀
        prefixes_to_remove = [
            "翻译结果：", "翻译：", "Translation:", "英文翻译：", "中文翻译：",
            "翻译为：", "译文：", "Result:", "答案：", "结果："
        ]
        
        for prefix in prefixes_to_remove:
            if cleaned.startswith(prefix):
                cleaned = cleaned[len(prefix):].strip()
                break
        
        return cleaned
    
    def batch_translate(self, texts: List[str], target_language: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        批量翻译多个文本
        
        Args:
            texts: 要翻译的文本列表
            target_language: 目标语言
        
        Returns:
            翻译结果列表
        """
        logger.info("开始批量翻译，共 {} 个文本".format(len(texts)))
        
        results = []
        success_count = 0
        
        for i, text in enumerate(texts):
            try:
                logger.debug("翻译文本 {}/{}".format(i + 1, len(texts)))
                result = self.translate(text, target_language)
                results.append(result)
                
                if result.get("success"):
                    success_count += 1
                    
            except Exception as e:
                logger.error("批量翻译第 {} 个文本失败: {}".format(i + 1, e))
                results.append({
                    "success": False,
                    "error": str(e),
                    "original_text": text,
                    "source_language": None,
                    "target_language": target_language,
                    "translated_text": None
                })
        
        logger.info("批量翻译完成: {}/{} 成功".format(success_count, len(texts)))
        return results
    
    def get_translation_info(self) -> Dict[str, Any]:
        """
        获取翻译器信息
        
        Returns:
            翻译器配置信息
        """
        model_info = self.model_manager.get_model_info()
        
        return {
            "available_models": model_info["available_models"],
            "total_models": model_info["total_models"],
            "providers": model_info["providers"],
            "max_retries": self.max_retries,
            "supported_languages": ["zh", "en"],
            "features": [
                "自动语言检测",
                "模型故障转移", 
                "批量翻译",
                "输入验证",
                "结果清理"
            ]
        }
    
    def test_translation(self) -> Dict[str, Any]:
        """
        测试翻译功能
        
        Returns:
            测试结果
        """
        test_cases = [
            {"text": "Hello, World!", "expected_lang": "zh"},
            {"text": "你好，世界！", "expected_lang": "en"}
        ]
        
        results = []
        success_count = 0
        
        for case in test_cases:
            try:
                result = self.translate(case["text"], case["expected_lang"])
                results.append({
                    "input": case["text"],
                    "expected_target": case["expected_lang"],
                    "success": result["success"],
                    "output": result.get("translated_text"),
                    "model_used": result.get("model_used")
                })
                
                if result["success"]:
                    success_count += 1
                    
            except Exception as e:
                results.append({
                    "input": case["text"],
                    "expected_target": case["expected_lang"],
                    "success": False,
                    "error": str(e)
                })
        
        return {
            "test_results": results,
            "success_rate": success_count / len(test_cases),
            "total_tests": len(test_cases),
            "passed_tests": success_count
        }