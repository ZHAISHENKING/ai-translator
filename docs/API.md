# API 文档

## TranslatorAgent 类

`TranslatorAgent` 是翻译智能体的主要接口类，提供了完整的翻译功能。

### 初始化

```python
from translator_agent import TranslatorAgent

agent = TranslatorAgent()
```

### 方法说明

#### translate(text, target_language=None)

基础翻译功能。

**参数:**
- `text` (str): 要翻译的文本
- `target_language` (str, optional): 目标语言 ('zh' 或 'en')，如果为None则自动检测

**返回值:**
```python
{
    "success": bool,              # 翻译是否成功
    "original_text": str,         # 原始文本
    "source_language": str,       # 源语言
    "target_language": str,       # 目标语言
    "translated_text": str,       # 翻译结果
    "model_used": str,           # 使用的模型名称
    "error": str                 # 错误信息（失败时）
}
```

**示例:**
```python
result = agent.translate("你好世界")
print(result['translated_text'])  # "Hello, world"
```

#### travel_translate(text, target_language=None)

旅游景点专用翻译，针对旅游内容进行优化。

**参数:**
- `text` (str): 要翻译的旅游文本
- `target_language` (str, optional): 目标语言

**返回值:**
```python
{
    "success": bool,
    "original_text": str,
    "source_language": str,
    "target_language": str,
    "translated_text": str,
    "model_used": str,
    "is_travel_related": bool,    # 是否检测到旅游相关内容
    "translation_type": str,      # 翻译类型
    "error": str
}
```

**示例:**
```python
result = agent.travel_translate("故宫是中国明清两朝的皇家宫殿")
print(result['translated_text'])
print(f"旅游相关: {result['is_travel_related']}")
```

#### smart_translate(text, target_language=None)

智能翻译，自动判断是否使用旅游专用翻译模式。

**参数:**
- `text` (str): 要翻译的文本
- `target_language` (str, optional): 目标语言

**返回值:** 同 `translate()` 或 `travel_translate()`

**示例:**
```python
# 自动检测旅游内容并选择合适的翻译模式
result = agent.smart_translate("我想去长城旅游")
```

#### batch_translate(texts, target_language=None, use_travel_mode=False)

批量翻译多个文本。

**参数:**
- `texts` (list): 要翻译的文本列表
- `target_language` (str, optional): 目标语言
- `use_travel_mode` (bool): 是否强制使用旅游翻译模式

**返回值:** 翻译结果列表

**示例:**
```python
texts = ["你好", "谢谢", "再见"]
results = agent.batch_translate(texts)
for result in results:
    print(f"{result['original_text']} -> {result['translated_text']}")
```

#### generate_attraction_description(attraction_name, language='en')

生成景点介绍。

**参数:**
- `attraction_name` (str): 景点名称
- `language` (str): 目标语言 ('zh' 或 'en')

**返回值:**
```python
{
    "success": bool,
    "attraction_name": str,
    "generated_description": str,  # 生成的介绍内容
    "language": str,
    "model_used": str,
    "error": str
}
```

**示例:**
```python
result = agent.generate_attraction_description("天安门", language='en')
if result['success']:
    print(result['generated_description'])
```

#### suggest_attractions(location, language='zh')

推荐景点。

**参数:**
- `location` (str): 地点名称
- `language` (str): 返回语言 ('zh' 或 'en')

**返回值:**
```python
{
    "success": bool,
    "location": str,
    "suggestions": str,           # 推荐内容
    "language": str,
    "model_used": str,
    "error": str
}
```

**示例:**
```python
result = agent.suggest_attractions("北京", language='zh')
if result['success']:
    print(result['suggestions'])
```

#### get_system_info()

获取系统信息。

**返回值:**
```python
{
    "agent_version": str,
    "core_translator": {
        "available_models": list,
        "max_retries": int,
        "supported_languages": list,
        "features": list
    },
    "features": list,
    "supported_languages": list,
    "translation_modes": list
}
```

**示例:**
```python
info = agent.get_system_info()
print(f"可用模型: {info['core_translator']['available_models']}")
```

## ModelManager 类

模型管理器，负责多模型的选择和调用。

### 初始化

```python
from model_manager import ModelManager

manager = ModelManager()
```

### 主要方法

#### get_available_models()

获取当前可用的模型列表。

**返回值:** ModelConfig 对象列表

#### get_best_model(task_type='general')

根据任务类型选择最佳模型。

**参数:**
- `task_type` (str): 任务类型 ('general', 'travel', 'professional')

**返回值:** ModelConfig 对象或 None

#### call_model_sync(model, messages, **kwargs)

同步调用指定模型。

**参数:**
- `model` (ModelConfig): 模型配置
- `messages` (list): 消息列表
- `**kwargs`: 额外参数

**返回值:** 模型响应文本或 None

## CoreTranslator 类

核心翻译功能实现。

### 主要方法

#### detect_language(text)

检测文本语言。

**参数:**
- `text` (str): 输入文本

**返回值:** 语言代码 ('zh' 或 'en')

#### translate(text, target_language=None)

执行翻译。参数和返回值同 `TranslatorAgent.translate()`。

## TravelTranslator 类

继承自 `CoreTranslator`，专门用于旅游内容翻译。

### 额外方法

#### is_travel_related(text)

判断文本是否与旅游相关。

**参数:**
- `text` (str): 输入文本

**返回值:** bool

## 错误处理

所有翻译方法都包含错误处理机制：

1. **成功响应:** `success` 字段为 `True`，包含翻译结果
2. **失败响应:** `success` 字段为 `False`，`error` 字段包含错误信息

常见错误类型：
- API密钥无效
- 网络连接问题
- 模型调用失败
- 输入文本为空
- 不支持的语言

## 配置参数

### 环境变量

- `OPENAI_API_KEY`: OpenAI API密钥
- `ANTHROPIC_API_KEY`: Anthropic API密钥
- `OPENAI_BASE_URL`: OpenAI API基础URL
- `DEFAULT_MODEL`: 默认使用的模型
- `LOG_LEVEL`: 日志级别
- `MAX_RETRIES`: 最大重试次数
- `TIMEOUT`: 请求超时时间

### 模型配置

每个模型包含以下配置：
- `name`: 模型名称
- `provider`: 提供商 (openai/anthropic)
- `max_tokens`: 最大令牌数
- `temperature`: 生成温度
- `available`: 是否可用

## 最佳实践

1. **API密钥管理**: 使用环境变量存储API密钥，不要硬编码
2. **错误处理**: 始终检查返回结果的 `success` 字段
3. **批量处理**: 对于大量文本，使用 `batch_translate()` 方法
4. **智能翻译**: 优先使用 `smart_translate()` 让系统自动选择最佳模式
5. **日志记录**: 设置合适的日志级别以便调试

## 性能优化

1. **模型选择**: 根据需求选择合适的模型平衡质量和成本
2. **重试机制**: 系统内置重试机制，无需手动重试
3. **故障转移**: 多模型配置确保高可用性
4. **缓存**: 考虑为频繁翻译的内容添加缓存机制（需要自己实现）