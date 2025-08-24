# Translation Agent - 智能翻译代理

[![Python](https://img.shields.io/badge/Python-3.7%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Tests](https://img.shields.io/badge/Tests-Pytest-red.svg)](https://pytest.org/)

一个功能强大的智能中英文翻译工具，专为旅行景点介绍和基础翻译场景而设计。支持多种大语言模型，提供智能翻译模式选择和专业的旅游内容翻译。

## 🌟 核心特性

- **🌍 智能语言识别**: 自动检测输入语言类型
- **🏛️ 旅行景点专业翻译**: 专门优化的景点和旅游内容翻译
- **🔄 基础中英文互译**: 支持日常对话、文档和专业内容翻译
- **🤖 多模型支持**: 自动匹配最佳大语言模型（通义千问、Claude）
- **🛡️ 智能故障转移**: 多模型备份确保服务高可用性
- **🎯 智能翻译模式**: 自动选择最适合的翻译策略
- **📝 景点介绍生成**: AI生成专业的景点介绍文案
- **🗺️ 景点推荐**: 智能推荐旅游目的地景点
- **🔧 批量翻译**: 支持多文本批量处理
- **💻 多种使用方式**: 命令行、Python API、REST API

## 📁 项目结构

```
translation-agent/
├── src/translation_agent/          # 源代码包
│   ├── core/                      # 核心模块
│   │   ├── agent.py               # 翻译智能体主类
│   │   ├── model_manager.py       # 模型管理器
│   │   ├── core_translator.py     # 核心翻译器
│   │   ├── travel_translator.py   # 旅游翻译器
│   │   └── exceptions.py          # 异常定义
│   ├── api/                       # FastAPI模块
│   │   ├── app.py                 # FastAPI应用
│   │   ├── routes.py              # API路由
│   │   ├── models.py              # 数据模型
│   │   └── server.py              # 服务器启动脚本
│   ├── cli/                       # 命令行界面
│   │   └── main.py                # CLI主模块
│   └── utils/                     # 工具模块
│       ├── config.py              # 配置管理
│       ├── logger.py              # 日志工具
│       ├── validators.py          # 数据验证
│       └── language_detector.py   # 语言检测
├── tests/                         # 测试模块
│   ├── unit/                      # 单元测试
│   ├── integration/               # 集成测试
│   └── api/                       # API测试
├── docs/                          # 文档
├── scripts/                       # 脚本文件
├── deployment/                    # 部署配置
├── pyproject.toml                 # 项目配置
├── setup.py                       # 安装配置
└── README.md                      # 项目说明
```

## 🚀 快速开始

### 1. 环境要求

- Python 3.7+
- pip或conda包管理器
- 网络连接（用于API调用）

### 2. 安装

#### 从PyPI安装（推荐）

```bash
pip install translation-agent
```

#### 从源码安装

```bash
# 克隆项目
git clone https://github.com/your-org/translation-agent.git
cd translation-agent

# 安装开发环境
pip install -e .[dev]

# 或仅安装基础功能
pip install -e .
```

### 3. 配置API密钥

创建`.env`文件并配置API密钥：

```bash
# 复制配置模板
cp .env.example .env

# 编辑配置文件，至少配置一个API密钥
DASHSCOPE_API_KEY=your_dashscope_api_key_here    # 通义千问（推荐）
ANTHROPIC_API_KEY=your_anthropic_api_key_here    # Claude（备用）
```

### 4. 验证安装

```bash
# 命令行测试
translation-agent info

# Python API测试
python -c "from translation_agent import TranslatorAgent; print('安装成功!')"
```

## 💻 使用方法

### 命令行界面 (CLI)

```bash
# 基础翻译
translation-agent translate "Hello, world!" --target zh

# 旅游专用翻译
translation-agent travel "故宫是中国明清两朝的皇家宫殿"

# 智能翻译（自动选择模式）
translation-agent smart "我想去长城旅游"

# 生成景点介绍
translation-agent generate "黄山" --language en

# 推荐景点
translation-agent suggest "巴黎" --language zh

# 交互模式
translation-agent interactive

# 查看系统信息
translation-agent info

# 运行系统测试
translation-agent test
```

### Python API

```python
from translation_agent import TranslatorAgent

# 创建翻译智能体
agent = TranslatorAgent()

# 基础翻译
result = agent.translate("你好世界", target_language="en")
print(f"译文: {result['translated_text']}")

# 旅游专用翻译
result = agent.travel_translate("故宫是中国明清两朝的皇家宫殿")
print(f"译文: {result['translated_text']}")

# 智能翻译（自动模式选择）
result = agent.smart_translate("我想去北京旅游")
print(f"译文: {result['translated_text']}")

# 批量翻译
texts = ["你好", "谢谢", "再见"]
results = agent.batch_translate(texts, target_language="en")

# 生成景点介绍
result = agent.generate_attraction_description("天安门", language="en")
print(result['generated_description'])

# 推荐景点
result = agent.suggest_attractions("北京", language="zh")
print(result['suggestions'])
```

### REST API

#### 启动API服务

```bash
# 开发模式
translation-api --mode dev

# 生产模式
translation-api --mode prod --host 0.0.0.0 --port 8000 --workers 4

# 使用部署脚本
./scripts/deploy.sh local --port 8000
```

#### API文档

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **健康检查**: http://localhost:8000/api/v1/health

#### API调用示例

```bash
# 基础翻译
curl -X POST "http://localhost:8000/api/v1/translate" \
     -H "Content-Type: application/json" \
     -d '{"text": "Hello, world!", "target_language": "zh"}'

# 旅游翻译
curl -X POST "http://localhost:8000/api/v1/travel-translate" \
     -H "Content-Type: application/json" \
     -d '{"text": "故宫是中国明清两朝的皇家宫殿", "target_language": "en"}'

# 智能翻译
curl -X POST "http://localhost:8000/api/v1/smart-translate" \
     -H "Content-Type: application/json" \
     -d '{"text": "我想去长城旅游", "target_language": "en"}'

# 批量翻译
curl -X POST "http://localhost:8000/api/v1/batch-translate" \
     -H "Content-Type: application/json" \
     -d '{"texts": ["你好", "谢谢", "再见"], "target_language": "en"}'
```

## 🐳 Docker部署

### 快速启动

```bash
# 使用Docker Compose
docker-compose up -d

# 或使用部署脚本
./scripts/deploy.sh docker
```

### 自定义构建

```bash
# 构建镜像
docker build -t translation-agent .

# 运行容器
docker run -d \
  --name translation-agent \
  -p 8000:8000 \
  --env-file .env \
  translation-agent
```

## 🧪 开发与测试

### 开发环境设置

```bash
# 克隆项目
git clone https://github.com/your-org/translation-agent.git
cd translation-agent

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# 安装开发依赖
pip install -e .[dev]

# 设置pre-commit钩子
pre-commit install
```

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定类型的测试
pytest tests/unit/          # 单元测试
pytest tests/integration/   # 集成测试
pytest tests/api/           # API测试

# 生成覆盖率报告
pytest --cov=translation_agent --cov-report=html
```

### 代码质量检查

```bash
# 代码格式化
black src/ tests/

# 导入排序
isort src/ tests/

# 代码检查
flake8 src/ tests/

# 类型检查
mypy src/
```

## 📊 监控与日志

### 日志配置

```python
from translation_agent.utils.logger import setup_logging

# 设置日志级别和输出
setup_logging(
    level="INFO",
    log_file="logs/translation_agent.log"
)
```

### 性能监控

- **健康检查**: `/api/v1/health`
- **系统信息**: `/api/v1/info`
- **指标监控**: Prometheus + Grafana（可选）

## 🛠️ 配置说明

### 环境变量

| 变量名 | 描述 | 默认值 |
|--------|------|--------|
| `DASHSCOPE_API_KEY` | 通义千问API密钥 | 无 |
| `ANTHROPIC_API_KEY` | Anthropic API密钥 | 无 |
| `LOG_LEVEL` | 日志级别 | INFO |
| `API_HOST` | API服务主机 | 127.0.0.1 |
| `API_PORT` | API服务端口 | 8000 |
| `API_WORKERS` | API工作进程数 | 4 |
| `ENVIRONMENT` | 运行环境 | development |

### 高级配置

更多配置选项请参考 [配置文档](docs/configuration.md)。

## 📚 文档

- [API文档](docs/api.md)
- [开发指南](docs/development.md)
- [部署指南](docs/deployment.md)
- [配置说明](docs/configuration.md)
- [故障排除](docs/troubleshooting.md)

## 🤝 贡献指南

我们欢迎所有形式的贡献！请查看 [贡献指南](CONTRIBUTING.md) 了解详情。

### 贡献流程

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

## 📄 许可证

本项目使用 MIT 许可证。详情请见 [LICENSE](LICENSE) 文件。

## 🆘 支持与帮助

- 🐛 [报告问题](https://github.com/your-org/translation-agent/issues)
- 💬 [讨论区](https://github.com/your-org/translation-agent/discussions)
- 📧 邮件支持: support@translation-agent.com
- 📖 [常见问题](docs/faq.md)

## 🎯 路线图

- [ ] 支持更多语言对（日语、韩语、法语等）
- [ ] 增加语音识别和语音合成功能
- [ ] 文档翻译（PDF、Word等格式）
- [ ] 专业领域翻译模式（医学、法律、技术等）
- [ ] Web界面
- [ ] 移动端应用

## 🙏 致谢

感谢以下开源项目和服务：

- [FastAPI](https://fastapi.tiangolo.com/) - 现代、高性能的Web框架
- [Pydantic](https://pydantic-docs.helpmanual.io/) - 数据验证和设置管理
- [Rich](https://rich.readthedocs.io/) - 美观的终端输出
- [Click](https://click.palletsprojects.com/) - 命令行界面创建工具
- [通义千问](https://tongyi.aliyun.com/) - 阿里云大语言模型
- [Claude](https://www.anthropic.com/) - Anthropic大语言模型

---

⭐ 如果这个项目对您有帮助，请给它一个星标！

📢 关注我们获取最新更新和功能发布。