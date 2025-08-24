# FastAPI 使用指南

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install fastapi uvicorn[standard] python-multipart
```

### 2. 启动API服务

#### 开发模式（推荐）
```bash
# 使用启动脚本（推荐）
python start_api.py --mode dev

# 或直接使用uvicorn
python -m uvicorn api_app:app --reload --host 127.0.0.1 --port 8000
```

#### 生产模式
```bash
# 使用启动脚本
python start_api.py --mode prod --host 0.0.0.0 --port 8000 --workers 4

# 或使用Gunicorn（推荐）
python start_api.py --mode gunicorn --host 0.0.0.0 --port 8000 --workers 4
```

### 3. 访问API文档

启动服务后，在浏览器中访问：

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **根路径**: http://localhost:8000 （自动重定向到文档）

## 📋 API 端点说明

### 系统管理

#### 健康检查
- **URL**: `GET /api/v1/health`
- **描述**: 检查API服务和模型的健康状态
- **响应示例**:
```json
{
  "status": "healthy",
  "timestamp": "2024-08-24T12:00:00Z",
  "version": "1.0.0",
  "uptime": 3600.0,
  "models_status": {
    "qwen-turbo": "available",
    "claude-3-haiku": "available"
  }
}
```

#### 系统信息
- **URL**: `GET /api/v1/info`
- **描述**: 获取翻译智能体的详细配置信息
- **响应示例**:
```json
{
  "agent_version": "1.0.0",
  "available_models": ["qwen-turbo", "qwen-plus"],
  "supported_languages": ["zh", "en"],
  "translation_modes": ["basic", "travel", "smart"],
  "features": ["基础翻译", "旅游翻译", "智能翻译"],
  "max_retries": 3
}
```

### 翻译服务

#### 基础翻译
- **URL**: `POST /api/v1/translate`
- **描述**: 执行基础的中英文翻译
- **请求体**:
```json
{
  "text": "Hello, world!",
  "target_language": "zh"
}
```
- **响应示例**:
```json
{
  "success": true,
  "original_text": "Hello, world!",
  "translated_text": "你好，世界！",
  "source_language": "en",
  "target_language": "zh",
  "model_used": "qwen-turbo"
}
```

#### 旅游专用翻译
- **URL**: `POST /api/v1/travel-translate`
- **描述**: 针对旅游内容优化的专业翻译
- **请求体**:
```json
{
  "text": "故宫是明清两朝的皇家宫殿",
  "target_language": "en"
}
```
- **响应示例**:
```json
{
  "success": true,
  "original_text": "故宫是明清两朝的皇家宫殿",
  "translated_text": "The Forbidden City is the imperial palace of the Ming and Qing dynasties",
  "source_language": "zh",
  "target_language": "en",
  "model_used": "qwen-max",
  "is_travel_related": true,
  "translation_type": "travel_optimized"
}
```

#### 智能翻译
- **URL**: `POST /api/v1/smart-translate`
- **描述**: 自动判断内容类型并选择最适合的翻译模式
- **请求体**:
```json
{
  "text": "我想去长城旅游",
  "target_language": "en"
}
```

#### 批量翻译
- **URL**: `POST /api/v1/batch-translate`
- **描述**: 同时翻译多个文本（最多50个）
- **请求体**:
```json
{
  "texts": ["你好", "谢谢", "再见"],
  "target_language": "en",
  "use_travel_mode": false
}
```
- **响应示例**:
```json
{
  "success": true,
  "results": [
    {
      "success": true,
      "original_text": "你好",
      "translated_text": "Hello",
      "source_language": "zh",
      "target_language": "en",
      "model_used": "qwen-turbo"
    }
  ],
  "total_count": 3,
  "success_count": 3
}
```

### 景点服务

#### 生成景点介绍
- **URL**: `POST /api/v1/generate-attraction`
- **描述**: AI生成指定景点的专业介绍文案
- **请求体**:
```json
{
  "attraction_name": "天安门",
  "language": "en"
}
```
- **响应示例**:
```json
{
  "success": true,
  "attraction_name": "天安门",
  "generated_description": "Tiananmen Square is located in the heart of Beijing...",
  "language": "en",
  "model_used": "qwen-turbo"
}
```

#### 推荐景点
- **URL**: `POST /api/v1/suggest-attractions`
- **描述**: 根据地点智能推荐相关的旅游景点
- **请求体**:
```json
{
  "location": "北京",
  "language": "zh"
}
```

## 🔧 配置和部署

### 环境变量配置

API服务支持以下环境变量：

```bash
# API服务配置
API_HOST=0.0.0.0              # 绑定地址
API_PORT=8000                 # 端口号
API_WORKERS=4                 # 工作进程数
API_RELOAD=false              # 是否启用自动重载

# 速率限制
RATE_LIMIT_PER_MINUTE=60      # 每分钟请求限制

# 模型配置
DASHSCOPE_API_KEY=your_key    # 通义千问API密钥
ANTHROPIC_API_KEY=your_key    # Anthropic API密钥

# 应用配置
LOG_LEVEL=INFO                # 日志级别
MAX_RETRIES=3                 # 最大重试次数
TIMEOUT=30                    # 请求超时时间
```

### Docker 部署

#### 构建镜像
```bash
docker build -t translation-agent .
```

#### 运行容器
```bash
docker run -d \
  --name translation-api \
  -p 8000:8000 \
  --env-file .env \
  translation-agent
```

#### 使用 Docker Compose
```bash
# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

### 生产环境部署建议

1. **使用 Gunicorn**
```bash
gunicorn api_app:app \
  -w 4 \
  -k uvicorn.workers.UvicornWorker \
  -b 0.0.0.0:8000 \
  --log-level info
```

2. **使用 Nginx 反向代理**
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

3. **配置HTTPS**
```bash
# 使用 Let's Encrypt
certbot --nginx -d your-domain.com
```

## 🧪 测试

### 运行测试套件
```bash
# 启动API服务后运行测试
python test_api.py

# 测试特定功能
python test_api.py --test translate
python test_api.py --test health

# 测试远程服务
python test_api.py --url http://your-server:8000
```

### 手动测试

#### 使用 curl
```bash
# 健康检查
curl http://localhost:8000/api/v1/health

# 基础翻译
curl -X POST "http://localhost:8000/api/v1/translate" \
     -H "Content-Type: application/json" \
     -d '{"text": "Hello", "target_language": "zh"}'
```

#### 使用 Python requests
```python
import requests

# 基础翻译
response = requests.post(
    "http://localhost:8000/api/v1/translate",
    json={"text": "Hello", "target_language": "zh"}
)
print(response.json())
```

## 📊 性能和限制

### 请求限制
- **速率限制**: 默认每分钟60个请求
- **批量翻译**: 最多50个文本
- **文本长度**: 建议不超过5000字符

### 性能建议
1. **生产环境**: 使用多个worker进程
2. **缓存**: 考虑添加Redis缓存重复翻译
3. **负载均衡**: 部署多个实例
4. **监控**: 使用健康检查端点监控服务状态

### 错误处理
API返回统一的错误格式：
```json
{
  "success": false,
  "error": "错误描述",
  "error_code": "ERROR_CODE",
  "details": {"additional": "information"}
}
```

常见错误码：
- `RATE_LIMIT_EXCEEDED`: 请求频率过高
- `TRANSLATION_ERROR`: 翻译失败
- `MODEL_UNAVAILABLE`: 模型不可用
- `INVALID_PARAMETER`: 参数无效

## 🔒 安全考虑

1. **API密钥保护**: 不要在客户端暴露API密钥
2. **HTTPS**: 生产环境使用HTTPS
3. **速率限制**: 防止滥用
4. **输入验证**: API会验证所有输入参数
5. **日志记录**: 记录所有请求以便审计

## 📈 监控和日志

### 日志配置
```python
# 设置日志级别
LOG_LEVEL=DEBUG  # DEBUG, INFO, WARNING, ERROR
```

### 监控端点
- `/api/v1/health` - 健康检查
- `/api/v1/info` - 系统信息
- `/ping` - 简单ping检查

### 响应头信息
API会在响应头中包含有用信息：
- `X-Process-Time`: 处理时间
- `X-RateLimit-Limit`: 速率限制
- `X-RateLimit-Remaining`: 剩余请求数

## 🤝 集成示例

### JavaScript/Node.js
```javascript
const axios = require('axios');

async function translateText(text, targetLang = 'zh') {
  try {
    const response = await axios.post('http://localhost:8000/api/v1/translate', {
      text: text,
      target_language: targetLang
    });
    return response.data;
  } catch (error) {
    console.error('Translation failed:', error.response.data);
    throw error;
  }
}

// 使用示例
translateText('Hello, world!').then(result => {
  console.log('Translation:', result.translated_text);
});
```

### Python
```python
import requests

class TranslationAPI:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
    
    def translate(self, text, target_language=None):
        response = requests.post(
            f"{self.base_url}/api/v1/translate",
            json={"text": text, "target_language": target_language}
        )
        return response.json()
    
    def travel_translate(self, text, target_language=None):
        response = requests.post(
            f"{self.base_url}/api/v1/travel-translate",
            json={"text": text, "target_language": target_language}
        )
        return response.json()

# 使用示例
api = TranslationAPI()
result = api.translate("Hello, world!", "zh")
print(result['translated_text'])
```

---

通过这个API服务，您可以轻松地将翻译功能集成到任何应用程序中！🎉