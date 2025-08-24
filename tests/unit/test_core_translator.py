"""
Core Module Unit Tests
======================

测试核心翻译功能模块
"""

import pytest
from unittest.mock import Mock, patch

from src.translation_agent.core.core_translator import CoreTranslator
from src.translation_agent.core.exceptions import TranslationError, ValidationError


@pytest.mark.unit
class TestCoreTranslator:
    """测试核心翻译器"""
    
    def test_init(self, mock_model_manager):
        """测试初始化"""
        translator = CoreTranslator(mock_model_manager)
        assert translator.model_manager == mock_model_manager
        assert translator.max_retries == 3
    
    def test_translate_success(self, mock_model_manager, sample_texts):
        """测试成功翻译"""
        translator = CoreTranslator(mock_model_manager)
        
        result = translator.translate(sample_texts["english"][0], "zh")
        
        assert result["success"] is True
        assert result["original_text"] == sample_texts["english"][0]
        assert result["translated_text"] is not None
        assert result["model_used"] is not None
    
    def test_translate_empty_text(self, mock_model_manager):
        """测试空文本翻译"""
        translator = CoreTranslator(mock_model_manager)
        
        result = translator.translate("", "zh")
        
        assert result["success"] is False
        assert "error" in result
    
    def test_translate_same_language(self, mock_model_manager):
        """测试相同语言翻译"""
        translator = CoreTranslator(mock_model_manager)
        
        with patch('src.translation_agent.utils.language_detector.detect_language', return_value='zh'):
            result = translator.translate("你好", "zh")
        
        assert result["success"] is True
        assert result["translated_text"] == "你好"
        assert result["note"] is not None
    
    def test_translate_validation_error(self, mock_model_manager):
        """测试验证错误"""
        translator = CoreTranslator(mock_model_manager)
        
        # 测试超长文本
        long_text = "a" * 20000
        result = translator.translate(long_text, "zh")
        
        assert result["success"] is False
        assert "error" in result
    
    def test_batch_translate(self, mock_model_manager, sample_texts):
        """测试批量翻译"""
        translator = CoreTranslator(mock_model_manager)
        
        results = translator.batch_translate(sample_texts["english"], "zh")
        
        assert len(results) == len(sample_texts["english"])
        for result in results:
            assert "success" in result
            assert "original_text" in result
    
    def test_get_translation_info(self, mock_model_manager):
        """测试获取翻译器信息"""
        translator = CoreTranslator(mock_model_manager)
        
        info = translator.get_translation_info()
        
        assert "available_models" in info
        assert "max_retries" in info
        assert "supported_languages" in info
        assert "features" in info
    
    def test_test_translation(self, mock_model_manager):
        """测试翻译功能测试"""
        translator = CoreTranslator(mock_model_manager)
        
        test_result = translator.test_translation()
        
        assert "test_results" in test_result
        assert "success_rate" in test_result
        assert "total_tests" in test_result
        assert "passed_tests" in test_result


@pytest.mark.unit
class TestTranslationErrorHandling:
    """测试翻译错误处理"""
    
    def test_model_manager_failure(self):
        """测试模型管理器失败"""
        mock_manager = Mock()
        mock_manager.get_best_model.side_effect = Exception("Model error")
        
        translator = CoreTranslator(mock_manager)
        result = translator.translate("test", "zh")
        
        assert result["success"] is False
        assert "error" in result
    
    def test_model_call_failure(self, mock_model_manager):
        """测试模型调用失败"""
        mock_model_manager.call_model.side_effect = Exception("API error")
        
        translator = CoreTranslator(mock_model_manager)
        
        with pytest.raises(TranslationError):
            translator.translate("test", "zh")
    
    def test_retry_mechanism(self, mock_model_manager):
        """测试重试机制"""
        # 模拟前两次失败，第三次成功
        mock_model_manager.call_model.side_effect = [
            Exception("First failure"),
            Exception("Second failure"),
            "Success result"
        ]
        
        translator = CoreTranslator(mock_model_manager)
        result = translator.translate("test", "zh")
        
        # 应该最终成功
        assert result["success"] is True