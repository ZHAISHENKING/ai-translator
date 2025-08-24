"""
旅行景点介绍专用翻译模块
专门优化的景点和旅游相关内容翻译
"""

import logging
from typing import Optional, Dict, Any, List

from .core_translator import CoreTranslator
from .model_manager import ModelManager
from .exceptions import TranslationError
from ..utils.language_detector import is_travel_related_text, detect_language, determine_target_language
from ..utils.validators import validate_text, validate_language
from ..utils.logger import get_logger

logger = get_logger(__name__)


class TravelTranslator(CoreTranslator):
    """旅行景点翻译器，继承自核心翻译器"""
    
    def __init__(self, model_manager: Optional[ModelManager] = None):
        super().__init__(model_manager)
        
        # 旅游相关关键词扩展
        self.travel_keywords = {
            'zh': [
                '景点', '旅游', '名胜', '古迹', '文物', '历史', '文化', '建筑', '宫殿', 
                '寺庙', '博物馆', '公园', '山', '湖', '河', '海', '岛', '城市', '古城',
                '风景', '美食', '特色', '传统', '节日', '庆典', '民俗', '手工艺',
                '景区', '度假村', '酒店', '民宿', '导游', '游客', '观光', '参观',
                '购物', '纪念品', '当地', '地标', '遗址', '世界遗产', '5A级', '4A级'
            ],
            'en': [
                'attraction', 'tourist', 'sightseeing', 'landmark', 'heritage', 'historic',
                'cultural', 'architecture', 'palace', 'temple', 'museum', 'park', 'mountain',
                'lake', 'river', 'sea', 'island', 'city', 'ancient', 'scenic', 'cuisine',
                'specialty', 'traditional', 'festival', 'celebration', 'folklore', 'handicraft',
                'resort', 'hotel', 'guide', 'visitor', 'tour', 'visit', 'shopping', 'souvenir',
                'local', 'monument', 'site', 'unesco', 'world heritage', 'destination'
            ]
        }
        
        logger.info("旅游翻译器初始化完成")
    
    def is_travel_related(self, text: str) -> bool:
        """
        判断文本是否与旅游相关
        
        Args:
            text: 输入文本
        
        Returns:
            是否为旅游相关内容
        """
        # 使用工具函数检测
        if is_travel_related_text(text):
            return True
        
        # 使用本地关键词进行补充检测
        text_lower = text.lower()
        
        # 检查中文关键词
        for keyword in self.travel_keywords['zh']:
            if keyword in text:
                return True
        
        # 检查英文关键词
        for keyword in self.travel_keywords['en']:
            if keyword in text_lower:
                return True
        
        return False
    
    def travel_translate(self, text: str, target_language: Optional[str] = None) -> Dict[str, Any]:
        """
        专门用于旅游景点介绍的翻译
        
        Args:
            text: 要翻译的景点介绍文本
            target_language: 目标语言 ('zh' 或 'en')
        
        Returns:
            包含翻译结果的字典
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
            
            # 检查是否为旅游相关内容
            is_travel = self.is_travel_related(text)
            
            logger.debug("旅游翻译请求: {} -> {}, 旅游相关: {}".format(
                source_language, final_target, is_travel))
            
            # 如果源语言和目标语言相同，直接返回原文
            if source_language == final_target:
                return {
                    "success": True,
                    "original_text": text,
                    "source_language": source_language,
                    "target_language": final_target,
                    "translated_text": text,
                    "model_used": None,
                    "is_travel_related": is_travel,
                    "translation_type": "travel_optimized",
                    "note": "源语言和目标语言相同，无需翻译"
                }
            
            # 选择适合旅游翻译的模型
            model = self.model_manager.get_best_model("travel")
            
            # 执行旅游专用翻译
            translated_text = self._perform_travel_translation(text, source_language, final_target, model)
            
            result = {
                "success": True,
                "original_text": text,
                "source_language": source_language,
                "target_language": final_target,
                "translated_text": translated_text,
                "model_used": model.name,
                "is_travel_related": is_travel,
                "translation_type": "travel_optimized"
            }
            
            logger.info("旅游翻译完成: {} 字符".format(len(text)))
            return result
        
        except Exception as e:
            logger.error("旅游翻译失败: {}".format(e))
            return {
                "success": False,
                "error": "旅游翻译失败: {}".format(str(e)),
                "original_text": text,
                "source_language": None,
                "target_language": target_language,
                "translated_text": None,
                "is_travel_related": False,
                "translation_type": "travel_optimized"
            }
    
    def _perform_travel_translation(self, text: str, source_lang: str, target_lang: str, model) -> str:
        """
        执行旅游专用翻译
        
        Args:
            text: 要翻译的文本
            source_lang: 源语言
            target_lang: 目标语言
            model: 使用的模型
        
        Returns:
            翻译结果
        """
        # 构建旅游专用翻译提示
        prompt = self._build_travel_translation_prompt(text, source_lang, target_lang)
        
        # 构建消息
        messages = [
            {"role": "system", "content": self._get_travel_system_prompt()},
            {"role": "user", "content": prompt}
        ]
        
        # 尝试翻译
        last_error = None
        
        for attempt in range(self.max_retries):
            try:
                logger.debug("旅游翻译尝试 {}/{}".format(attempt + 1, self.max_retries))
                
                result = self.model_manager.call_model(model, messages)
                if result:
                    cleaned_result = self._clean_translation_result(result)
                    if cleaned_result:
                        logger.debug("旅游翻译成功 (模型: {}, 尝试: {})".format(model.name, attempt + 1))
                        return cleaned_result
                
                last_error = "翻译返回空结果"
            
            except Exception as e:
                logger.warning("旅游翻译尝试 {} 失败: {}".format(attempt + 1, e))
                last_error = str(e)
                
                # 尝试其他模型
                if attempt < self.max_retries - 1:
                    available_models = self.model_manager.get_available_models()
                    for alt_model in available_models:
                        if alt_model.name != model.name:
                            try:
                                result = self.model_manager.call_model(alt_model, messages)
                                if result:
                                    cleaned_result = self._clean_translation_result(result)
                                    if cleaned_result:
                                        logger.info("使用备用模型旅游翻译成功: {}".format(alt_model.name))
                                        return cleaned_result
                            except Exception:
                                continue
        
        # 所有尝试都失败
        error_msg = "所有旅游翻译尝试都失败，最后错误: {}".format(last_error)
        logger.error(error_msg)
        raise TranslationError(error_msg, "TRAVEL_TRANSLATION_FAILED")
    
    def _get_travel_system_prompt(self) -> str:
        """获取旅游翻译的系统提示"""
        return """你是一个专业的旅游景点翻译专家，专门负责旅游景点介绍、文化遗产、历史建筑等旅游相关内容的翻译。

请注意以下要求：
1. 保持翻译的文化准确性和专业性
2. 对于专有名词（景点名称、历史人物、文化概念等）要准确翻译
3. 保持译文的吸引力和可读性，适合旅游宣传
4. 尊重文化差异，避免文化冲突
5. 只返回翻译结果，不要包含任何解释

你的翻译应该既准确又能激发读者的兴趣。"""
    
    def _build_travel_translation_prompt(self, text: str, source_lang: str, target_lang: str) -> str:
        """
        构建旅游专用翻译提示词
        
        Args:
            text: 要翻译的文本
            source_lang: 源语言
            target_lang: 目标语言
        
        Returns:
            翻译提示词
        """
        if source_lang == 'zh' and target_lang == 'en':
            return """请将以下中文旅游景点介绍翻译成英文，要求：
1. 翻译准确、自然，符合英文旅游宣传的表达习惯
2. 保持文化特色和历史背景的准确性
3. 使译文生动有趣，能够吸引外国游客

要翻译的内容：
{}

只返回翻译结果，不要包含任何解释。""".format(text)
        
        elif source_lang == 'en' and target_lang == 'zh':
            return """请将以下英文旅游景点介绍翻译成中文，要求：
1. 翻译准确、自然，符合中文旅游宣传的表达习惯
2. 保持文化特色和历史背景的准确性
3. 使译文生动有趣，能够吸引中国游客

要翻译的内容：
{}

只返回翻译结果，不要包含任何解释。""".format(text)
        
        else:
            return """请将以下旅游相关内容从{}翻译成{}：

{}

只返回翻译结果，不要包含任何解释。""".format(source_lang, target_lang, text)
    
    def generate_attraction_description(self, attraction_name: str, language: str = 'en') -> Dict[str, Any]:
        """
        生成景点介绍
        
        Args:
            attraction_name: 景点名称
            language: 生成语言 ('zh' 或 'en')
        
        Returns:
            生成结果字典
        """
        try:
            # 验证输入
            attraction_name = validate_text(attraction_name, max_length=100)
            language = validate_language(language)
            
            logger.info("生成景点介绍: {} ({})".format(attraction_name, language))
            
            # 选择模型
            model = self.model_manager.get_best_model("travel")
            
            # 构建生成提示
            prompt = self._build_generation_prompt(attraction_name, language)
            
            messages = [
                {"role": "system", "content": "你是一个专业的旅游内容创作专家，能够生成吸引人的景点介绍。"},
                {"role": "user", "content": prompt}
            ]
            
            # 执行生成
            result = self.model_manager.call_model(model, messages)
            
            if result:
                cleaned_result = self._clean_translation_result(result)
                return {
                    "success": True,
                    "attraction_name": attraction_name,
                    "generated_description": cleaned_result,
                    "language": language,
                    "model_used": model.name
                }
            else:
                return {
                    "success": False,
                    "attraction_name": attraction_name,
                    "error": "生成失败",
                    "language": language
                }
        
        except Exception as e:
            logger.error("生成景点介绍失败: {}".format(e))
            return {
                "success": False,
                "attraction_name": attraction_name,
                "error": "生成失败: {}".format(str(e)),
                "language": language
            }
    
    def _build_generation_prompt(self, attraction_name: str, language: str) -> str:
        """构建景点介绍生成提示"""
        if language == 'zh':
            return """请为景点"{}"生成一段专业的中文介绍，要求：
1. 内容准确、有吸引力
2. 包含历史背景、文化特色、主要看点
3. 语言生动，适合旅游宣传
4. 长度控制在200字左右

只返回介绍内容，不要包含标题或其他解释。""".format(attraction_name)
        else:
            return """Please generate a professional English description for the attraction "{}", with requirements:
1. Accurate and attractive content
2. Include historical background, cultural features, and main highlights  
3. Vivid language suitable for tourism promotion
4. Around 150 words in length

Only return the description content, no titles or explanations.""".format(attraction_name)
    
    def suggest_attractions(self, location: str, language: str = 'zh') -> Dict[str, Any]:
        """
        推荐景点
        
        Args:
            location: 地点名称
            language: 返回语言
        
        Returns:
            推荐结果字典
        """
        try:
            # 验证输入
            location = validate_text(location, max_length=100)
            language = validate_language(language)
            
            logger.info("推荐景点: {} ({})".format(location, language))
            
            # 选择模型
            model = self.model_manager.get_best_model("travel")
            
            # 构建推荐提示
            prompt = self._build_suggestion_prompt(location, language)
            
            messages = [
                {"role": "system", "content": "你是一个专业的旅游顾问，能够为游客提供准确的景点推荐。"},
                {"role": "user", "content": prompt}
            ]
            
            # 执行推荐
            result = self.model_manager.call_model(model, messages)
            
            if result:
                cleaned_result = self._clean_translation_result(result)
                return {
                    "success": True,
                    "location": location,
                    "suggestions": cleaned_result,
                    "language": language,
                    "model_used": model.name
                }
            else:
                return {
                    "success": False,
                    "location": location,
                    "error": "推荐失败",
                    "language": language
                }
        
        except Exception as e:
            logger.error("推荐景点失败: {}".format(e))
            return {
                "success": False,
                "location": location,
                "error": "推荐失败: {}".format(str(e)),
                "language": language
            }
    
    def _build_suggestion_prompt(self, location: str, language: str) -> str:
        """构建景点推荐提示"""
        if language == 'zh':
            return """请为"{}"推荐5个最值得游览的景点，要求：
1. 景点知名度高、有代表性
2. 包含景点名称和简短介绍
3. 按重要性排序
4. 格式清晰，便于阅读

只返回推荐内容，不要包含其他解释。""".format(location)
        else:
            return """Please recommend 5 most worthwhile attractions in "{}", with requirements:
1. Well-known and representative attractions
2. Include attraction names and brief descriptions
3. Ranked by importance
4. Clear format, easy to read

Only return the recommendation content, no other explanations.""".format(location)
    
    def get_travel_translation_info(self) -> Dict[str, Any]:
        """获取旅游翻译器信息"""
        base_info = self.get_translation_info()
        
        travel_features = base_info["features"] + [
            "旅游内容识别",
            "文化准确性保证",
            "景点介绍生成",
            "景点推荐功能",
            "专业旅游术语处理"
        ]
        
        return {
            **base_info,
            "translation_type": "travel_optimized",
            "features": travel_features,
            "travel_keywords_count": {
                "zh": len(self.travel_keywords['zh']),
                "en": len(self.travel_keywords['en'])
            }
        }