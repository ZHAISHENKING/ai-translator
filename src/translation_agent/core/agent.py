"""
翻译智能体主类
整合所有翻译功能的统一接口
"""

import logging
from typing import Optional, Dict, Any, List

from .core_translator import CoreTranslator
from .travel_translator import TravelTranslator
from .model_manager import ModelManager
from .exceptions import TranslationError, ModelNotFoundError, ConfigurationError
from ..utils.config import get_config
from ..utils.logger import get_logger, setup_logging
from ..utils.validators import validate_batch_texts

logger = get_logger(__name__)


class TranslatorAgent:
    """翻译智能体主类"""
    
    def __init__(self, config: Optional[Dict] = None):
        """
        初始化翻译智能体
        
        Args:
            config: 可选的配置字典
        """
        try:
            # 设置日志
            setup_logging()
            
            # 初始化配置
            if config:
                from ..utils.config import init_config
                init_config()
            
            # 初始化模型管理器
            self.model_manager = ModelManager(config or {})
            
            # 初始化翻译器
            self.core_translator = CoreTranslator(self.model_manager)
            self.travel_translator = TravelTranslator(self.model_manager)
            
            logger.info("翻译智能体初始化成功")
        except Exception as e:
            logger.error("翻译智能体初始化失败: {}".format(e))
            raise ConfigurationError(
                "翻译智能体初始化失败: {}".format(str(e)),
                details={"error": str(e)}
            )
    
    def translate(self, text: str, target_language: Optional[str] = None) -> Dict[str, Any]:
        """
        基础翻译功能
        
        Args:
            text: 要翻译的文本
            target_language: 目标语言 ('zh' 或 'en')
        
        Returns:
            翻译结果字典
        """
        logger.debug("执行基础翻译")
        return self.core_translator.translate(text, target_language)
    
    def travel_translate(self, text: str, target_language: Optional[str] = None) -> Dict[str, Any]:
        """
        旅游景点专用翻译
        
        Args:
            text: 要翻译的旅游文本
            target_language: 目标语言 ('zh' 或 'en')
        
        Returns:
            翻译结果字典
        """
        logger.debug("执行旅游专用翻译")
        return self.travel_translator.travel_translate(text, target_language)
    
    def smart_translate(self, text: str, target_language: Optional[str] = None) -> Dict[str, Any]:
        """
        智能翻译：自动判断是否使用旅游专用翻译
        
        Args:
            text: 要翻译的文本
            target_language: 目标语言
        
        Returns:
            翻译结果字典
        """
        # 检查是否为旅游相关内容
        if self.travel_translator.is_travel_related(text):
            logger.info("检测到旅游相关内容，使用专用翻译模式")
            result = self.travel_translate(text, target_language)
            result["translation_type"] = "smart_travel"
            return result
        else:
            logger.info("使用基础翻译模式")
            result = self.translate(text, target_language)
            result["translation_type"] = "smart_basic"
            return result
    
    def batch_translate(self, texts: List[str], target_language: Optional[str] = None, 
                       use_travel_mode: bool = False) -> List[Dict[str, Any]]:
        """
        批量翻译
        
        Args:
            texts: 要翻译的文本列表
            target_language: 目标语言
            use_travel_mode: 是否强制使用旅游翻译模式
        
        Returns:
            翻译结果列表
        """
        try:
            # 验证输入
            texts = validate_batch_texts(texts)
            
            logger.info("开始批量翻译，共 {} 个文本".format(len(texts)))
            
            if use_travel_mode:
                return self.travel_translator.batch_translate(texts, target_language)
            else:
                # 使用智能模式批量翻译
                results = []
                for i, text in enumerate(texts):
                    logger.debug("批量翻译进度: {}/{}".format(i + 1, len(texts)))
                    result = self.smart_translate(text, target_language)
                    results.append(result)
                
                logger.info("批量翻译完成")
                return results
        
        except Exception as e:
            logger.error("批量翻译失败: {}".format(e))
            raise TranslationError(
                "批量翻译失败: {}".format(str(e)),
                "BATCH_TRANSLATION_FAILED"
            )
    
    def generate_attraction_description(self, attraction_name: str, language: str = 'en') -> Dict[str, Any]:
        """
        生成景点介绍
        
        Args:
            attraction_name: 景点名称
            language: 目标语言
        
        Returns:
            生成结果字典
        """
        logger.info("生成景点介绍: {}".format(attraction_name))
        return self.travel_translator.generate_attraction_description(attraction_name, language)
    
    def suggest_attractions(self, location: str, language: str = 'zh') -> Dict[str, Any]:
        """
        推荐景点
        
        Args:
            location: 地点名称
            language: 返回语言
        
        Returns:
            推荐结果字典
        """
        logger.info("推荐景点: {}".format(location))
        return self.travel_translator.suggest_attractions(location, language)
    
    def test_system(self) -> Dict[str, Any]:
        """
        测试系统功能
        
        Returns:
            测试结果字典
        """
        logger.info("开始系统测试")
        
        test_results = {
            "model_manager": self._test_model_manager(),
            "core_translator": self._test_core_translator(),
            "travel_translator": self._test_travel_translator(),
            "overall_status": "unknown"
        }
        
        # 计算总体状态
        all_passed = all(result.get("status") == "passed" for result in test_results.values() if isinstance(result, dict))
        test_results["overall_status"] = "passed" if all_passed else "failed"
        
        logger.info("系统测试完成，状态: {}".format(test_results["overall_status"]))
        return test_results
    
    def _test_model_manager(self) -> Dict[str, Any]:
        """测试模型管理器"""
        try:
            available_models = self.model_manager.get_available_models()
            if available_models:
                return {"status": "passed", "available_models": len(available_models)}
            else:
                return {"status": "failed", "error": "没有可用模型"}
        except Exception as e:
            return {"status": "failed", "error": str(e)}
    
    def _test_core_translator(self) -> Dict[str, Any]:
        """测试核心翻译器"""
        try:
            result = self.core_translator.test_translation()
            if result["success_rate"] > 0:
                return {"status": "passed", "success_rate": result["success_rate"]}
            else:
                return {"status": "failed", "error": "翻译测试失败"}
        except Exception as e:
            return {"status": "failed", "error": str(e)}
    
    def _test_travel_translator(self) -> Dict[str, Any]:
        """测试旅游翻译器"""
        try:
            # 测试旅游内容识别
            test_text = "故宫是中国明清两朝的皇家宫殿"
            is_travel = self.travel_translator.is_travel_related(test_text)
            
            if is_travel:
                return {"status": "passed", "travel_detection": True}
            else:
                return {"status": "failed", "error": "旅游内容识别失败"}
        except Exception as e:
            return {"status": "failed", "error": str(e)}
    
    def get_system_info(self) -> Dict[str, Any]:
        """
        获取系统信息
        
        Returns:
            系统信息字典
        """
        try:
            core_info = self.core_translator.get_translation_info()
            travel_info = self.travel_translator.get_travel_translation_info()
            config = get_config()
            
            return {
                "agent_version": "1.1.0",
                "environment": config.get("environment", "unknown"),
                "debug_mode": config.is_debug(),
                "core_translator": core_info,
                "travel_translator": {
                    "available_models": travel_info["available_models"],
                    "travel_keywords_count": travel_info["travel_keywords_count"],
                    "features": travel_info["features"]
                },
                "features": [
                    "基础中英文互译",
                    "旅游景点专业翻译", 
                    "智能翻译模式选择",
                    "批量翻译",
                    "景点介绍生成",
                    "景点推荐",
                    "系统自检",
                    "配置管理",
                    "日志记录"
                ],
                "supported_languages": ["zh", "en"],
                "translation_modes": ["basic", "travel", "smart"],
                "api_status": self._get_api_status()
            }
        except Exception as e:
            logger.error("获取系统信息失败: {}".format(e))
            return {
                "agent_version": "1.1.0",
                "error": "获取系统信息失败: {}".format(str(e)),
                "features": [],
                "supported_languages": [],
                "translation_modes": []
            }
    
    def _get_api_status(self) -> Dict[str, Any]:
        """获取API状态"""
        model_info = self.model_manager.get_model_info()
        
        return {
            "total_models": model_info["total_models"],
            "available_models": len(model_info["available_models"]),
            "qwen_status": model_info["qwen_client_status"],
            "anthropic_status": model_info["anthropic_client_status"]
        }
    
    def get_health_status(self) -> Dict[str, Any]:
        """
        获取健康状态
        
        Returns:
            健康状态字典
        """
        try:
            available_models = self.model_manager.get_available_models()
            
            if not available_models:
                return {
                    "status": "unhealthy",
                    "message": "没有可用的翻译模型",
                    "timestamp": self._get_timestamp()
                }
            
            # 快速测试翻译功能
            try:
                test_result = self.translate("test", "zh")
                if test_result.get("success"):
                    return {
                        "status": "healthy",
                        "message": "所有服务正常运行",
                        "available_models": len(available_models),
                        "timestamp": self._get_timestamp()
                    }
                else:
                    return {
                        "status": "degraded",
                        "message": "翻译功能异常",
                        "available_models": len(available_models),
                        "timestamp": self._get_timestamp()
                    }
            except Exception as e:
                return {
                    "status": "unhealthy",
                    "message": "翻译测试失败: {}".format(str(e)),
                    "available_models": len(available_models),
                    "timestamp": self._get_timestamp()
                }
        
        except Exception as e:
            return {
                "status": "unhealthy",
                "message": "健康检查失败: {}".format(str(e)),
                "timestamp": self._get_timestamp()
            }
    
    def _get_timestamp(self) -> str:
        """获取当前时间戳"""
        from datetime import datetime
        return datetime.now().isoformat()


# 为了保持向后兼容性，提供简单的工厂函数
def create_translator_agent(config: Optional[Dict] = None) -> TranslatorAgent:
    """
    创建翻译智能体实例
    
    Args:
        config: 可选配置
        
    Returns:
        翻译智能体实例
    """
    return TranslatorAgent(config)