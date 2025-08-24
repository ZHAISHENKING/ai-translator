# 通义千问使用指南

## 🎯 为什么选择通义千问？

由于OpenAI在国内访问速度较慢且可能存在网络限制，我们已将项目的主要大语言模型替换为阿里云的通义千问系列模型。通义千问具有以下优势：

### ✨ 主要优势
- **🚀 访问速度快** - 国内服务器，响应迅速
- **🛡️ 稳定可靠** - 无网络限制，服务稳定
- **💰 价格优惠** - 相比国外模型成本更低
- **🌏 中文优化** - 对中文理解和翻译质量更佳
- **📈 持续改进** - 阿里云持续优化模型性能

## 🔑 如何获取通义千问API密钥

### 1. 注册阿里云账号
1. 访问 [阿里云官网](https://www.aliyun.com/)
2. 点击"免费注册"创建账号
3. 完成实名认证（个人或企业）

### 2. 开通DashScope服务
1. 登录阿里云控制台
2. 搜索并进入"模型服务灵积（DashScope）"
3. 点击"立即开通"服务
4. 同意服务协议并开通

### 3. 获取API密钥
1. 在DashScope控制台中找到"API-KEY管理"
2. 点击"创建新的API-KEY"
3. 设置密钥名称和权限
4. 复制生成的API密钥（格式类似：sk-xxxxxxxxxxxxxxxxxxxxxx）

### 4. 配置到项目中
将获取的API密钥配置到 `.env` 文件中：
```bash
DASHSCOPE_API_KEY=sk-your-actual-api-key-here
```

## 💳 费用说明

### 免费额度
- 新用户通常可获得一定的免费调用额度
- 具体额度请查看DashScope控制台

### 付费价格
| 模型 | 输入价格 | 输出价格 | 适用场景 |
|-----|---------|---------|----------|
| qwen-turbo | 约 ¥0.008/千tokens | 约 ¥0.008/千tokens | 日常翻译 |
| qwen-plus | 约 ¥0.02/千tokens | 约 ¥0.02/千tokens | 高质量翻译 |
| qwen-max | 约 ¥0.12/千tokens | 约 ¥0.12/千tokens | 专业翻译 |

*注：具体价格以阿里云官网为准，价格可能有变动*

## 🚀 快速开始

### 1. 安装依赖
```bash
pip install dashscope
```

### 2. 配置API密钥
```bash
# 方法一：使用配置向导
python setup.py

# 方法二：手动编辑.env文件
cp .env.example .env
# 编辑.env文件，设置DASHSCOPE_API_KEY
```

### 3. 测试连接
```bash
python main.py info
```

### 4. 开始翻译
```bash
# 基础翻译
python main.py translate "Hello, world!"

# 旅游翻译
python main.py travel-translate "故宫是明清两朝的皇家宫殿"

# 交互模式
python main.py interactive
```

## 📊 模型选择建议

### qwen-turbo （推荐日常使用）
- **适用场景**: 日常对话翻译、简单文档翻译
- **特点**: 速度快、成本低、质量好
- **推荐指数**: ⭐⭐⭐⭐⭐

### qwen-plus （推荐专业使用）
- **适用场景**: 商务文档、学术论文、技术文档
- **特点**: 高质量翻译、上下文理解好
- **推荐指数**: ⭐⭐⭐⭐

### qwen-max （顶级质量）
- **适用场景**: 重要文档、出版物、高端客户
- **特点**: 最高质量、最强理解能力
- **推荐指数**: ⭐⭐⭐⭐⭐

## 🔧 高级配置

### 自定义模型选择策略
在 `model_manager.py` 中可以调整模型选择策略：

```python
# 对于成本敏感场景，优先使用turbo
preferred_order = ["qwen-turbo", "qwen-plus", "qwen-max"]

# 对于质量优先场景，优先使用max
preferred_order = ["qwen-max", "qwen-plus", "qwen-turbo"]
```

### 调整调用参数
可以在调用时调整参数：
```python
agent = TranslatorAgent()
result = agent.translate("text", max_tokens=2000, temperature=0.1)
```

## 🆚 与其他模型的对比

| 特性 | 通义千问 | OpenAI GPT | Anthropic Claude |
|-----|---------|-----------|-----------------|
| 国内访问速度 | ⭐⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐ |
| 中文理解 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| 价格优势 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |
| 服务稳定性 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| 翻译质量 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |

## 🔧 故障排除

### 常见问题

#### 1. API密钥无效
```
错误：Invalid API key
解决：检查API密钥是否正确复制，确保没有多余空格
```

#### 2. 余额不足
```
错误：Insufficient balance
解决：登录阿里云控制台充值或检查免费额度使用情况
```

#### 3. 调用频率限制
```
错误：Rate limit exceeded
解决：降低调用频率或升级到更高等级的服务
```

#### 4. 网络连接问题
```
错误：Connection timeout
解决：检查网络连接，确保可以访问阿里云服务
```

### 调试技巧

1. **开启详细日志**
   ```bash
   echo "LOG_LEVEL=DEBUG" >> .env
   ```

2. **测试API连接**
   ```python
   import dashscope
   dashscope.api_key = "your-api-key"
   
   response = dashscope.Generation.call(
       model="qwen-turbo",
       messages=[{"role": "user", "content": "测试"}]
   )
   print(response)
   ```

## 📚 更多资源

- [阿里云DashScope官方文档](https://help.aliyun.com/zh/dashscope/)
- [通义千问API参考](https://help.aliyun.com/zh/dashscope/developer-reference/api-details)
- [价格计算器](https://www.aliyun.com/price/product)

## 🤝 技术支持

如果遇到问题，可以：
1. 查看本项目的 [故障排除指南](README.md#故障排除)
2. 提交 [GitHub Issue](../../issues)
3. 联系阿里云技术支持

---

*通过选择通义千问，您将获得更快的访问速度和更好的中文翻译体验！* 🚀