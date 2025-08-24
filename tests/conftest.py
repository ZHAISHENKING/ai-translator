"""
Pytest配置文件
提供测试夹具和全局配置
"""

import pytest
import asyncio
from unittest.mock import Mock, MagicMock
from typing import Dict, Any

from src.translation_agent.core.agent import TranslatorAgent
from src.translation_agent.core.model_manager import ModelManager
from src.translation_agent.utils.config import Config


@pytest.fixture(scope="session")
def event_loop():
    """创建事件循环"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def mock_config():
    """模拟配置"""
    config = {
        "dashscope_api_key": "test_dashscope_key",
        "anthropic_api_key": "test_anthropic_key",
        "log_level": "DEBUG",
        "debug": True,
        "environment": "test"
    }
    return Config()


@pytest.fixture
def mock_model_manager():
    """模拟模型管理器"""
    manager = Mock(spec=ModelManager)
    
    # 模拟可用模型
    mock_model = Mock()
    mock_model.name = "test-model"
    mock_model.provider.value = "test"
    
    manager.get_available_models.return_value = [mock_model]
    manager.get_best_model.return_value = mock_model
    manager.call_model.return_value = "测试翻译结果"
    manager.get_model_info.return_value = {
        "total_models": 1,
        "available_models": ["test-model"],
        "providers": ["test"],
        "qwen_client_status": True,
        "anthropic_client_status": False
    }
    
    return manager


@pytest.fixture
def mock_translator_agent():
    """模拟翻译智能体"""
    agent = Mock(spec=TranslatorAgent)
    
    # 模拟翻译结果
    translation_result = {
        "success": True,
        "original_text": "Hello",
        "translated_text": "你好",
        "source_language": "en",
        "target_language": "zh",
        "model_used": "test-model"
    }
    
    agent.translate.return_value = translation_result
    agent.travel_translate.return_value = {**translation_result, "is_travel_related": True}
    agent.smart_translate.return_value = {**translation_result, "translation_type": "smart_basic"}
    agent.batch_translate.return_value = [translation_result]
    
    # 模拟景点服务
    agent.generate_attraction_description.return_value = {
        "success": True,
        "attraction_name": "测试景点",
        "generated_description": "这是一个测试景点",
        "language": "zh",
        "model_used": "test-model"
    }
    
    agent.suggest_attractions.return_value = {
        "success": True,
        "location": "测试城市",
        "suggestions": "1. 景点A\n2. 景点B",
        "language": "zh",
        "model_used": "test-model"
    }
    
    # 模拟系统信息
    agent.get_system_info.return_value = {
        "agent_version": "1.1.0",
        "environment": "test",
        "debug_mode": True,
        "core_translator": {
            "available_models": ["test-model"],
            "providers": ["test"]
        },
        "features": ["基础翻译", "旅游翻译"],
        "supported_languages": ["zh", "en"],
        "translation_modes": ["basic", "travel", "smart"],
        "api_status": {
            "total_models": 1,
            "available_models": 1,
            "qwen_status": True,
            "anthropic_status": False
        }
    }
    
    # 模拟健康状态
    agent.get_health_status.return_value = {
        "status": "healthy",
        "message": "所有服务正常运行",
        "available_models": 1,
        "timestamp": "2024-01-01T00:00:00"
    }
    
    # 模拟系统测试
    agent.test_system.return_value = {
        "model_manager": {"status": "passed", "available_models": 1},
        "core_translator": {"status": "passed", "success_rate": 1.0},
        "travel_translator": {"status": "passed", "travel_detection": True},
        "overall_status": "passed"
    }
    
    return agent


@pytest.fixture
def sample_texts():
    """示例文本数据"""
    return {
        "english": [
            "Hello, world!",
            "How are you?",
            "Good morning",
        ],
        "chinese": [
            "你好，世界！",
            "你好吗？",
            "早上好",
        ],
        "travel_english": [
            "The Great Wall of China is a magnificent ancient structure.",
            "This museum houses precious cultural artifacts.",
            "The scenic spot offers breathtaking mountain views.",
        ],
        "travel_chinese": [
            "长城是中国古代伟大的建筑奇迹。",
            "这座博物馆收藏着珍贵的文物。",
            "这个景点有令人惊叹的山景。",
        ]
    }


@pytest.fixture
def api_test_data():
    """API测试数据"""
    return {
        "translate_request": {
            "text": "Hello, world!",
            "target_language": "zh"
        },
        "travel_translate_request": {
            "text": "The Great Wall is amazing",
            "target_language": "zh"
        },
        "smart_translate_request": {
            "text": "我想去旅游",
            "target_language": "en"
        },
        "batch_translate_request": {
            "texts": ["Hello", "World"],
            "target_language": "zh",
            "use_travel_mode": False
        },
        "generate_attraction_request": {
            "attraction_name": "故宫",
            "language": "en"
        },
        "suggest_attractions_request": {
            "location": "北京",
            "language": "zh"
        }
    }


@pytest.mark.asyncio
async def async_mock_call(*args, **kwargs):
    """异步模拟调用"""
    return "异步测试结果"


# 测试标记
pytest_plugins = []

# 自定义标记
def pytest_configure(config):
    """配置自定义测试标记"""
    config.addinivalue_line("markers", "unit: 单元测试")
    config.addinivalue_line("markers", "integration: 集成测试")
    config.addinivalue_line("markers", "api: API测试")
    config.addinivalue_line("markers", "slow: 慢速测试")


# 测试数据库清理
@pytest.fixture(autouse=True)
def cleanup():
    """自动清理测试数据"""
    yield
    # 在这里可以添加测试后的清理逻辑


# 环境变量设置
@pytest.fixture(scope="session", autouse=True)
def setup_test_environment(monkeypatch):
    """设置测试环境"""
    # 设置测试环境变量
    monkeypatch.setenv("ENVIRONMENT", "test")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("DEBUG", "true")
    
    # 模拟API密钥
    monkeypatch.setenv("DASHSCOPE_API_KEY", "test_dashscope_key")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test_anthropic_key")