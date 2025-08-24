"""
API Endpoints Tests
===================

测试FastAPI API端点
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch

from src.translation_agent.api.app import create_app
from src.translation_agent.api.routes import init_translator_agent


@pytest.fixture
def test_app(mock_translator_agent):
    """创建测试应用"""
    app = create_app()
    
    # 初始化模拟的翻译智能体
    init_translator_agent(mock_translator_agent)
    
    return app


@pytest.fixture
def client(test_app):
    """创建测试客户端"""
    return TestClient(test_app)


@pytest.mark.api
class TestHealthEndpoints:
    """测试健康检查端点"""
    
    def test_health_check(self, client):
        """测试健康检查"""
        response = client.get("/api/v1/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "message" in data
        assert "timestamp" in data
    
    def test_system_info(self, client):
        """测试系统信息"""
        response = client.get("/api/v1/info")
        
        assert response.status_code == 200
        data = response.json()
        assert data["agent_version"] == "1.1.0"
        assert "available_models" in data
        assert "supported_languages" in data
        assert "features" in data


@pytest.mark.api
class TestTranslationEndpoints:
    """测试翻译端点"""
    
    def test_basic_translate(self, client, api_test_data):
        """测试基础翻译"""
        response = client.post(
            "/api/v1/translate",
            json=api_test_data["translate_request"]
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["original_text"] == api_test_data["translate_request"]["text"]
        assert data["translated_text"] is not None
    
    def test_travel_translate(self, client, api_test_data):
        """测试旅游翻译"""
        response = client.post(
            "/api/v1/travel-translate",
            json=api_test_data["travel_translate_request"]
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["is_travel_related"] is True
    
    def test_smart_translate(self, client, api_test_data):
        """测试智能翻译"""
        response = client.post(
            "/api/v1/smart-translate",
            json=api_test_data["smart_translate_request"]
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "translation_type" in data
    
    def test_batch_translate(self, client, api_test_data):
        """测试批量翻译"""
        response = client.post(
            "/api/v1/batch-translate",
            json=api_test_data["batch_translate_request"]
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert len(data["results"]) == len(api_test_data["batch_translate_request"]["texts"])
        assert data["total_count"] == len(api_test_data["batch_translate_request"]["texts"])
        assert data["success_count"] >= 0
    
    def test_translate_validation_error(self, client):
        """测试翻译验证错误"""
        # 空文本
        response = client.post(
            "/api/v1/translate",
            json={"text": "", "target_language": "zh"}
        )
        
        assert response.status_code == 422  # 验证错误
    
    def test_translate_missing_field(self, client):
        """测试缺少必填字段"""
        response = client.post(
            "/api/v1/translate",
            json={"target_language": "zh"}  # 缺少text字段
        )
        
        assert response.status_code == 422


@pytest.mark.api
class TestAttractionEndpoints:
    """测试景点服务端点"""
    
    def test_generate_attraction(self, client, api_test_data):
        """测试生成景点介绍"""
        response = client.post(
            "/api/v1/generate-attraction",
            json=api_test_data["generate_attraction_request"]
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["attraction_name"] == api_test_data["generate_attraction_request"]["attraction_name"]
        assert data["generated_description"] is not None
    
    def test_suggest_attractions(self, client, api_test_data):
        """测试推荐景点"""
        response = client.post(
            "/api/v1/suggest-attractions",
            json=api_test_data["suggest_attractions_request"]
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["location"] == api_test_data["suggest_attractions_request"]["location"]
        assert data["suggestions"] is not None


@pytest.mark.api
class TestSystemEndpoints:
    """测试系统管理端点"""
    
    def test_list_models(self, client):
        """测试获取模型列表"""
        response = client.get("/api/v1/models")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "models" in data
        assert "total_count" in data
    
    def test_list_languages(self, client):
        """测试获取语言列表"""
        response = client.get("/api/v1/languages")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "languages" in data
        assert len(data["languages"]) >= 2  # 至少支持中英文
    
    def test_system_test(self, client):
        """测试系统功能测试"""
        response = client.post("/api/v1/test")
        
        assert response.status_code == 200
        data = response.json()
        assert "success" in data
        assert "results" in data
        assert "timestamp" in data


@pytest.mark.api
class TestErrorHandling:
    """测试错误处理"""
    
    def test_invalid_endpoint(self, client):
        """测试无效端点"""
        response = client.get("/api/v1/invalid-endpoint")
        
        assert response.status_code == 404
    
    def test_invalid_method(self, client):
        """测试无效HTTP方法"""
        response = client.put("/api/v1/translate")
        
        assert response.status_code == 405
    
    def test_invalid_json(self, client):
        """测试无效JSON"""
        response = client.post(
            "/api/v1/translate",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 422
    
    @patch('src.translation_agent.api.routes.get_translator_agent')
    def test_service_unavailable(self, mock_get_agent, client):
        """测试服务不可用"""
        mock_get_agent.side_effect = Exception("Service error")
        
        response = client.get("/api/v1/health")
        
        assert response.status_code == 503


@pytest.mark.api
class TestRootEndpoint:
    """测试根端点"""
    
    def test_root_endpoint(self, client):
        """测试根路径"""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert data["service"] == "Translation Agent API"
        assert data["version"] == "1.1.0"
        assert data["status"] == "running"
        assert "docs" in data
        assert "health" in data


@pytest.mark.api
@pytest.mark.slow
class TestPerformance:
    """测试性能"""
    
    def test_concurrent_requests(self, client, api_test_data):
        """测试并发请求"""
        import concurrent.futures
        import time
        
        def make_request():
            return client.post(
                "/api/v1/translate",
                json=api_test_data["translate_request"]
            )
        
        start_time = time.time()
        
        # 发送10个并发请求
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(make_request) for _ in range(10)]
            responses = [future.result() for future in futures]
        
        end_time = time.time()
        
        # 检查所有请求都成功
        for response in responses:
            assert response.status_code == 200
        
        # 检查响应时间合理（应该小于10秒）
        assert end_time - start_time < 10