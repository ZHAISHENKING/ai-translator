#!/usr/bin/env python3
"""
简化版FastAPI应用，用于测试基本功能
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn

# 创建FastAPI应用
app = FastAPI(
    title="翻译智能体 API",
    description="一个简化的翻译API服务，支持中英文互译",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 请求模型
class TranslateRequest(BaseModel):
    text: str
    target_language: str = "en"

# 响应模型
class TranslateResponse(BaseModel):
    success: bool
    original_text: str
    translated_text: str = None
    error: str = None

# 基础路由
@app.get("/")
async def root():
    return {"message": "翻译智能体 API 服务正在运行"}

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "translation-api"}

@app.post("/translate", response_model=TranslateResponse)
async def translate(request: TranslateRequest):
    """基础翻译功能（模拟）"""
    try:
        # 这里是一个简单的模拟翻译逻辑
        # 在实际应用中，这里会调用翻译智能体
        
        original_text = request.text
        target_lang = request.target_language
        
        # 简单的翻译模拟
        if target_lang.lower() == "zh":
            if "hello" in original_text.lower():
                translated = original_text.replace("hello", "你好").replace("Hello", "你好")
            elif "world" in original_text.lower():
                translated = original_text.replace("world", "世界").replace("World", "世界")
            else:
                translated = "【翻译】" + original_text
        else:
            if "你好" in original_text:
                translated = original_text.replace("你好", "hello")
            elif "世界" in original_text:
                translated = original_text.replace("世界", "world")
            else:
                translated = "[Translation]" + original_text
        
        return TranslateResponse(
            success=True,
            original_text=original_text,
            translated_text=translated
        )
        
    except Exception as e:
        return TranslateResponse(
            success=False,
            original_text=request.text,
            error=str(e)
        )

@app.get("/info")
async def info():
    """系统信息"""
    return {
        "service": "翻译智能体 API",
        "version": "1.0.0",
        "status": "运行中",
        "features": [
            "中英文翻译",
            "API文档",
            "健康检查"
        ]
    }

if __name__ == "__main__":
    print("🚀 启动简化版翻译API服务...")
    print("📖 API文档: http://127.0.0.1:8001/docs")
    print("📋 ReDoc: http://127.0.0.1:8001/redoc")
    print("❤️ 健康检查: http://127.0.0.1:8001/health")
    
    uvicorn.run(
        app, 
        host="127.0.0.1", 
        port=8001, 
        reload=True,
        log_level="info"
    )