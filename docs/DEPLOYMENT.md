# 🚀 部署说明

## 环境配置

### 1. 克隆项目后的首要步骤

```bash
# 1. 克隆项目
git clone <repository-url>
cd py-base-chat

# 2. 复制环境变量模板
cp .env.example .env

# 3. 编辑 .env 文件，添加您的API密钥
nano .env  # 或使用您喜欢的编辑器
```

### 2. 必需的API密钥配置

在 `.env` 文件中至少配置一个API密钥：

```bash
# 通义千问API密钥（推荐）
DASHSCOPE_API_KEY=your_actual_dashscope_api_key_here

# Anthropic API密钥（备用）
ANTHROPIC_API_KEY=your_actual_anthropic_api_key_here
```

**⚠️ 重要提醒：**
- 不要将真实的API密钥提交到版本控制中
- `.env` 文件已被 `.gitignore` 忽略
- 只有 `.env.example` 文件会被跟踪，它不包含真实密钥

### 3. 获取API密钥

#### 通义千问（阿里云DashScope）
1. 访问 [阿里云DashScope控制台](https://dashscope.console.aliyun.com/)
2. 注册/登录阿里云账号
3. 开通DashScope服务
4. 创建API密钥

#### Anthropic Claude
1. 访问 [Anthropic Console](https://console.anthropic.com/)
2. 注册/登录账号
3. 创建API密钥

### 4. 安装和运行

```bash
# 安装依赖
pip install -r requirements.txt

# 验证配置
python scripts/run_cli.py info

# 运行测试
python scripts/run_cli.py test

# 启动CLI
python scripts/run_cli.py interactive
```

## 安全最佳实践

### 开发环境
- 使用 `.env` 文件存储敏感信息
- 不要在代码中硬编码API密钥
- 定期轮换API密钥

### 生产环境
- 使用环境变量而不是文件存储密钥
- 考虑使用密钥管理服务（如AWS Secrets Manager、Azure Key Vault等）
- 设置适当的访问权限和监控

### CI/CD环境
- 在CI/CD平台的环境变量中设置密钥
- 不要在日志中输出敏感信息
- 使用加密的环境变量

## 故障排除

### 常见问题

1. **API密钥未识别**
   ```bash
   # 检查环境变量是否正确加载
   python -c "import os; print('DASHSCOPE_API_KEY:', bool(os.getenv('DASHSCOPE_API_KEY')))"
   ```

2. **权限错误**
   ```bash
   # 确保脚本有执行权限
   chmod +x scripts/run_cli.py
   ```

3. **依赖问题**
   ```bash
   # 重新安装依赖
   pip install -r requirements.txt --force-reinstall
   ```

## 贡献指南

如果您要提交代码：

1. **确保不提交敏感信息**
   ```bash
   # 检查即将提交的文件
   git status
   git diff --cached
   ```

2. **遵循环境变量规范**
   - 新的配置项应添加到 `.env.example`
   - 在代码中使用环境变量而不是硬编码值
   - 为新的环境变量提供合理的默认值

3. **更新文档**
   - 如果添加了新的配置项，请更新此文档
   - 确保 README.md 中的示例是最新的

## 联系支持

如果您在配置过程中遇到问题：

1. 检查 [故障排除](docs/troubleshooting.md) 文档
2. 查看项目的 [Issues](https://github.com/your-org/translation-agent/issues)
3. 创建新的Issue并提供详细的错误信息