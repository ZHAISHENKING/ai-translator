"""
Translation Agent FastAPI Application
=====================================

FastAPI应用程序的主模块，整合所有组件
"""

import logging
import time
from contextlib import asynccontextmanager
from typing import Dict, Any, Optional

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from .routes import router, init_translator_agent
from .models import ErrorResponse
from ..core.agent import TranslatorAgent
from ..core.exceptions import TranslationError, ValidationError, ConfigurationError
from ..utils.config import get_config
from ..utils.logger import setup_logging, get_logger, log_api_request

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理
    
    处理应用启动和关闭时的初始化和清理工作
    """
    # 启动时的初始化
    logger.info("启动Translation Agent API服务...")
    
    try:
        # 设置日志
        setup_logging()
        
        # 创建翻译智能体
        config = get_config()
        agent = TranslatorAgent()
        
        # 初始化路由中的智能体
        init_translator_agent(agent)
        
        # 存储到应用状态
        app.state.translator_agent = agent
        app.state.config = config
        
        logger.info("Translation Agent API服务启动成功")
        
        yield
        
    except Exception as e:
        logger.error("应用启动失败: {}".format(e))
        raise
    
    # 关闭时的清理
    logger.info("正在关闭Translation Agent API服务...")


def create_app(config: Optional[Dict[str, Any]] = None) -> FastAPI:
    """
    创建FastAPI应用实例
    
    Args:
        config: 可选的配置字典
        
    Returns:
        配置好的FastAPI应用实例
    """
    
    # 创建FastAPI应用
    app = FastAPI(
        title="Translation Agent API",
        description="""
        # Translation Agent API
        
        智能翻译代理的REST API服务，提供以下功能：
        
        ## 🌟 主要功能
        
        ### 翻译服务
        - **基础翻译**: 标准的中英文互译
        - **旅游翻译**: 针对旅游内容优化的专业翻译
        - **智能翻译**: 自动选择最适合的翻译模式
        - **批量翻译**: 同时处理多个文本
        
        ### 景点服务
        - **景点介绍生成**: AI生成专业的景点介绍
        - **景点推荐**: 智能推荐旅游景点
        
        ### 系统服务
        - **健康检查**: 服务状态监控
        - **系统信息**: 获取系统配置和状态
        - **功能测试**: 完整的系统功能验证
        
        ## 🚀 特性
        
        - **多模型支持**: 支持通义千问、Claude等多种AI模型
        - **智能故障转移**: 自动切换可用模型
        - **专业优化**: 针对旅游场景的专业翻译
        - **高可用性**: 完善的错误处理和重试机制
        - **实时监控**: 详细的日志记录和性能监控
        
        ## 📚 使用说明
        
        1. 使用健康检查端点验证服务状态
        2. 查看系统信息了解可用功能
        3. 根据需要选择合适的翻译端点
        4. 查看API文档了解详细的参数说明
        
        ## 🛠️ 技术支持
        
        如有问题请查看系统日志或联系技术支持团队。
        """,
        version="1.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan
    )
    
    # 添加CORS中间件
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # 生产环境中应该配置具体的域名
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # 添加请求日志中间件
    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        """记录所有HTTP请求"""
        start_time = time.time()
        
        # 记录请求信息
        log_api_request({
            "method": request.method,
            "path": request.url.path,
            "client_ip": request.client.host if request.client else "unknown"
        })
        
        # 处理请求
        response = await call_next(request)
        
        # 记录响应信息
        duration_ms = (time.time() - start_time) * 1000
        logger.info("API请求完成: {} {} - {} - {:.2f}ms".format(
            request.method,
            request.url.path,
            response.status_code,
            duration_ms
        ))
        
        return response
    
    # 添加全局异常处理器
    @app.exception_handler(TranslationError)
    async def translation_error_handler(request: Request, exc: TranslationError):
        """处理翻译相关异常"""
        logger.error("翻译错误: {}".format(exc.message))
        
        return JSONResponse(
            status_code=500,
            content=ErrorResponse(
                success=False,
                error=exc.message,
                error_code=exc.error_code,
                details=exc.details
            ).dict()
        )
    
    @app.exception_handler(ValidationError)
    async def validation_error_handler(request: Request, exc: ValidationError):
        """处理验证错误"""
        logger.warning("验证错误: {}".format(exc.message))
        
        return JSONResponse(
            status_code=400,
            content=ErrorResponse(
                success=False,
                error=exc.message,
                error_code=exc.error_code,
                details=exc.details
            ).dict()
        )
    
    @app.exception_handler(ConfigurationError)
    async def configuration_error_handler(request: Request, exc: ConfigurationError):
        """处理配置错误"""
        logger.error("配置错误: {}".format(exc.message))
        
        return JSONResponse(
            status_code=503,
            content=ErrorResponse(
                success=False,
                error=exc.message,
                error_code=exc.error_code,
                details=exc.details
            ).dict()
        )
    
    @app.exception_handler(RequestValidationError)
    async def request_validation_error_handler(request: Request, exc: RequestValidationError):
        """处理请求验证错误"""
        logger.warning("请求验证错误: {}".format(exc.errors()))
        
        return JSONResponse(
            status_code=422,
            content=ErrorResponse(
                success=False,
                error="请求参数验证失败",
                error_code="REQUEST_VALIDATION_ERROR",
                details={"validation_errors": exc.errors()}
            ).dict()
        )
    
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        """处理HTTP异常"""
        return JSONResponse(
            status_code=exc.status_code,
            content=ErrorResponse(
                success=False,
                error=exc.detail,
                error_code="HTTP_ERROR",
                details={"status_code": exc.status_code}
            ).dict()
        )
    
    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        """处理未捕获的异常"""
        logger.error("未处理的异常: {}".format(exc))
        
        return JSONResponse(
            status_code=500,
            content=ErrorResponse(
                success=False,
                error="内部服务器错误",
                error_code="INTERNAL_ERROR",
                details={"message": str(exc)}
            ).dict()
        )
    
    # 添加根路径处理
    @app.get("/", tags=["根目录"])
    async def root():
        """API根路径，返回服务基本信息"""
        return {
            "service": "Translation Agent API",
            "version": "1.1.0",
            "status": "running",
            "docs": "/docs",
            "redoc": "/redoc",
            "health": "/api/v1/health",
            "info": "/api/v1/info"
        }
    
    # 包含API路由
    app.include_router(router)
    
    return app


# 导入time模块用于中间件
import time

# 创建默认应用实例
app = create_app()

# 如果直接运行此文件
if __name__ == "__main__":
    import uvicorn
    
    logger.info("直接启动FastAPI应用")
    uvicorn.run(
        "app:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )