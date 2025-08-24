# 项目结构说明

## 总览

Translation Agent 采用标准的Python包结构设计，便于团队协同开发、测试和部署。

```
py-base-chat/
├── src/                          # 源代码目录
│   └── translation_agent/        # 主包
│       ├── __init__.py           # 包初始化
│       ├── core/                 # 核心功能模块
│       │   ├── __init__.py
│       │   ├── agent.py          # 主翻译智能体
│       │   ├── core_translator.py # 核心翻译器
│       │   ├── travel_translator.py # 旅游专用翻译器
│       │   ├── model_manager.py  # 模型管理器
│       │   └── exceptions.py     # 异常定义
│       ├── api/                  # API服务模块
│       │   ├── __init__.py
│       │   ├── app.py           # FastAPI应用
│       │   ├── routes.py        # API路由
│       │   ├── models.py        # 数据模型
│       │   └── server.py        # 服务器启动
│       ├── cli/                  # 命令行界面
│       │   ├── __init__.py
│       │   └── main.py          # CLI主程序
│       └── utils/                # 工具模块
│           ├── __init__.py
│           ├── config.py        # 配置管理
│           ├── logger.py        # 日志工具
│           ├── language_detector.py # 语言检测
│           └── validators.py    # 验证工具
├── tests/                        # 测试目录
│   ├── conftest.py              # 测试配置
│   ├── test_core/               # 核心功能测试
│   ├── test_api/                # API测试
│   └── test_utils/              # 工具测试
├── docs/                         # 文档目录
│   ├── API.md                   # API文档
│   ├── API_GUIDE.md             # API使用指南
│   ├── QWEN_GUIDE.md            # 通义千问配置指南
│   └── ...                     # 其他文档
├── scripts/                      # 脚本目录
│   ├── run_cli.py               # CLI启动脚本
│   ├── run_api.py               # API启动脚本
│   └── deploy.sh                # 部署脚本
├── deployment/                   # 部署配置
│   ├── docker/                  # Docker配置
│   ├── kubernetes/              # K8s配置
│   └── nginx/                   # Nginx配置
├── .env.example                 # 环境变量示例
├── pyproject.toml               # 项目配置
├── setup.py                     # 安装配置
├── requirements.txt             # 依赖列表
├── README.md                    # 项目说明
├── CHANGELOG.md                 # 变更日志
├── Dockerfile                   # Docker镜像
└── docker-compose.yml           # Docker编排
```

## 核心模块说明

### src/translation_agent/core/
- **agent.py**: 主翻译智能体，提供统一的翻译接口
- **core_translator.py**: 基础翻译功能实现
- **travel_translator.py**: 旅游专用翻译功能
- **model_manager.py**: 大语言模型管理和切换
- **exceptions.py**: 自定义异常类定义

### src/translation_agent/api/
- **app.py**: FastAPI应用创建和配置
- **routes.py**: API路由定义和处理逻辑
- **models.py**: Pydantic数据模型定义
- **server.py**: API服务器启动入口

### src/translation_agent/cli/
- **main.py**: 命令行界面，支持交互式和命令式使用

### src/translation_agent/utils/
- **config.py**: 配置文件管理和环境变量处理
- **logger.py**: 统一的日志管理
- **language_detector.py**: 智能语言检测工具
- **validators.py**: 输入验证和数据校验

## 安装和使用

### 开发环境安装
```bash
# 克隆项目
git clone <repository-url>
cd py-base-chat

# 安装依赖
pip install -e .

# 安装开发依赖
pip install -e .[dev]
```

### 使用方式

#### 1. 命令行使用
```bash
# 直接使用安装的命令
translation-agent translate "Hello, world!" --target zh

# 或使用脚本
python scripts/run_cli.py
```

#### 2. API服务
```bash
# 启动API服务
translation-api

# 或使用脚本
python scripts/run_api.py

# 或使用启动脚本
python start_api.py --mode dev
```

#### 3. 作为库使用
```python
from translation_agent import TranslatorAgent

agent = TranslatorAgent()
result = agent.translate("Hello, world!", "zh")
print(result['translated_text'])
```

## 测试

```bash
# 运行所有测试
pytest

# 运行特定模块测试
pytest tests/test_core/

# 运行覆盖率测试
pytest --cov=translation_agent
```

## 部署

### Docker部署
```bash
# 构建镜像
docker build -t translation-agent .

# 运行容器
docker-compose up -d
```

### 生产部署
```bash
# 使用部署脚本
bash scripts/deploy.sh
```

## 开发规范

### 代码风格
- 使用Black进行代码格式化
- 使用Flake8进行代码检查
- 使用MyPy进行类型检查

### 提交规范
- 提交前运行测试：`pytest`
- 提交前格式化代码：`black .`
- 使用语义化的提交消息

### 新功能开发
1. 在对应的模块目录下开发功能
2. 添加单元测试
3. 更新文档
4. 提交代码审查

这种结构设计有利于：
- 模块化开发和维护
- 团队协作和代码复用
- 自动化测试和部署
- 包的发布和分发