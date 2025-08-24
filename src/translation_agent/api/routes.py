"""
Translation Agent API Routes
============================

FastAPI路由定义，提供所有翻译相关的REST API端点
"""

import time
import logging
from typing import Dict, Any
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from fastapi.responses import JSONResponse

from .models import (
    TranslateRequest, TravelTranslateRequest, SmartTranslateRequest, BatchTranslateRequest,
    GenerateAttractionRequest, SuggestAttractionsRequest,
    TranslationResponse, BatchTranslationResponse, AttractionResponse, SuggestionResponse,
    SystemInfoResponse, HealthResponse, ErrorResponse
)
from ..core.agent import TranslatorAgent
from ..core.exceptions import TranslationError, ValidationError, ModelNotFoundError
from ..utils.logger import get_logger, log_api_request, log_api_response

logger = get_logger(__name__)

# 创建路由器
router = APIRouter(prefix="/api/v1", tags=["Translation Agent API"])

# 全局翻译智能体实例 (将在应用启动时初始化)
_translator_agent: TranslatorAgent = None


def get_translator_agent() -> TranslatorAgent:
    """
    获取翻译智能体实例 (依赖注入)
    
    Returns:
        TranslatorAgent实例
        
    Raises:
        HTTPException: 当智能体未初始化时
    """
    global _translator_agent
    if _translator_agent is None:
        raise HTTPException(
            status_code=503,
            detail="Translation agent not initialized"
        )
    return _translator_agent


def init_translator_agent(agent: TranslatorAgent):
    """
    初始化全局翻译智能体实例
    
    Args:
        agent: 翻译智能体实例
    """
    global _translator_agent
    _translator_agent = agent
    logger.info("Translation agent initialized for API routes")


# ================================
# 健康检查和系统信息端点
# ================================

@router.get("/health", response_model=HealthResponse, tags=["系统"])
async def health_check(agent: TranslatorAgent = Depends(get_translator_agent)):
    """
    健康检查端点
    
    检查服务运行状态和核心功能可用性
    """
    try:
        health_status = agent.get_health_status()
        
        # 根据健康状态确定HTTP状态码
        status_code = 200
        if health_status["status"] == "unhealthy":
            status_code = 503
        elif health_status["status"] == "degraded":
            status_code = 200  # 降级但仍可用
        
        return JSONResponse(
            status_code=status_code,
            content=health_status
        )
    except Exception as e:
        logger.error("健康检查失败: {}".format(e))
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "message": "健康检查失败: {}".format(str(e)),
                "timestamp": time.time()
            }
        )


@router.get("/info", response_model=SystemInfoResponse, tags=["系统"])
async def get_system_info(agent: TranslatorAgent = Depends(get_translator_agent)):
    """
    获取系统信息
    
    返回系统版本、可用模型、支持功能等详细信息
    """
    try:
        system_info = agent.get_system_info()
        return SystemInfoResponse(**system_info)
    except Exception as e:
        logger.error("获取系统信息失败: {}".format(e))
        raise HTTPException(
            status_code=500,
            detail="获取系统信息失败: {}".format(str(e))
        )


# ================================
# 翻译功能端点
# ================================

@router.post("/translate", response_model=TranslationResponse, tags=["翻译"])
async def translate_text(
    request: TranslateRequest,
    agent: TranslatorAgent = Depends(get_translator_agent)
):
    """
    基础翻译
    
    提供标准的中英文互译功能，支持自动语言检测
    """
    start_time = time.time()
    
    try:
        logger.debug("执行基础翻译: {} 字符".format(len(request.text)))
        
        result = agent.translate(request.text, request.target_language)
        
        response = TranslationResponse(
            success=result['success'],
            original_text=result['original_text'],
            translated_text=result.get('translated_text'),
            source_language=result.get('source_language'),
            target_language=result.get('target_language'),
            ai_model_used=result.get('model_used'),
            error=result.get('error'),
            note=result.get('note')
        )
        
        # 记录API响应
        duration_ms = (time.time() - start_time) * 1000
        log_api_response({"status_code": 200, "duration_ms": duration_ms})
        
        return response
        
    except ValidationError as e:
        logger.warning("基础翻译参数验证失败: {}".format(e))
        raise HTTPException(status_code=400, detail=str(e))
    except TranslationError as e:
        logger.error("基础翻译失败: {}".format(e))
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error("基础翻译异常: {}".format(e))
        raise HTTPException(status_code=500, detail="翻译失败: {}".format(str(e)))


@router.post("/travel-translate", response_model=TranslationResponse, tags=["翻译"])
async def travel_translate_text(
    request: TravelTranslateRequest,
    agent: TranslatorAgent = Depends(get_translator_agent)
):
    """
    旅游专用翻译
    
    针对旅游景点、文化遗产等内容优化的专业翻译
    """
    start_time = time.time()
    
    try:
        logger.debug("执行旅游翻译: {} 字符".format(len(request.text)))
        
        result = agent.travel_translate(request.text, request.target_language)
        
        response = TranslationResponse(
            success=result['success'],
            original_text=result['original_text'],
            translated_text=result.get('translated_text'),
            source_language=result.get('source_language'),
            target_language=result.get('target_language'),
            ai_model_used=result.get('model_used'),
            is_travel_related=result.get('is_travel_related'),
            translation_type=result.get('translation_type'),
            error=result.get('error'),
            note=result.get('note')
        )
        
        # 记录API响应
        duration_ms = (time.time() - start_time) * 1000
        log_api_response({"status_code": 200, "duration_ms": duration_ms})
        
        return response
        
    except ValidationError as e:
        logger.warning("旅游翻译参数验证失败: {}".format(e))
        raise HTTPException(status_code=400, detail=str(e))
    except TranslationError as e:
        logger.error("旅游翻译失败: {}".format(e))
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error("旅游翻译异常: {}".format(e))
        raise HTTPException(status_code=500, detail="旅游翻译失败: {}".format(str(e)))


@router.post("/smart-translate", response_model=TranslationResponse, tags=["翻译"])
async def smart_translate_text(
    request: SmartTranslateRequest,
    agent: TranslatorAgent = Depends(get_translator_agent)
):
    """
    智能翻译
    
    自动判断内容类型并选择最适合的翻译模式
    """
    start_time = time.time()
    
    try:
        logger.debug("执行智能翻译: {} 字符".format(len(request.text)))
        
        result = agent.smart_translate(request.text, request.target_language)
        
        response = TranslationResponse(
            success=result['success'],
            original_text=result['original_text'],
            translated_text=result.get('translated_text'),
            source_language=result.get('source_language'),
            target_language=result.get('target_language'),
            ai_model_used=result.get('model_used'),
            is_travel_related=result.get('is_travel_related'),
            translation_type=result.get('translation_type'),
            error=result.get('error'),
            note=result.get('note')
        )
        
        # 记录API响应
        duration_ms = (time.time() - start_time) * 1000
        log_api_response({"status_code": 200, "duration_ms": duration_ms})
        
        return response
        
    except ValidationError as e:
        logger.warning("智能翻译参数验证失败: {}".format(e))
        raise HTTPException(status_code=400, detail=str(e))
    except TranslationError as e:
        logger.error("智能翻译失败: {}".format(e))
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error("智能翻译异常: {}".format(e))
        raise HTTPException(status_code=500, detail="智能翻译失败: {}".format(str(e)))


@router.post("/batch-translate", response_model=BatchTranslationResponse, tags=["翻译"])
async def batch_translate_texts(
    request: BatchTranslateRequest,
    background_tasks: BackgroundTasks,
    agent: TranslatorAgent = Depends(get_translator_agent)
):
    """
    批量翻译
    
    同时翻译多个文本，支持后台处理
    """
    start_time = time.time()
    
    try:
        logger.info("执行批量翻译: {} 个文本".format(len(request.texts)))
        
        # 检查文本数量限制
        if len(request.texts) > 50:
            raise HTTPException(
                status_code=400,
                detail="批量翻译最多支持50个文本"
            )
        
        results = agent.batch_translate(
            request.texts,
            request.target_language,
            request.use_travel_mode
        )
        
        # 转换结果格式
        translation_responses = []
        success_count = 0
        
        for result in results:
            response = TranslationResponse(
                success=result['success'],
                original_text=result['original_text'],
                translated_text=result.get('translated_text'),
                source_language=result.get('source_language'),
                target_language=result.get('target_language'),
                ai_model_used=result.get('model_used'),
                is_travel_related=result.get('is_travel_related'),
                translation_type=result.get('translation_type'),
                error=result.get('error'),
                note=result.get('note')
            )
            translation_responses.append(response)
            
            if result['success']:
                success_count += 1
        
        batch_response = BatchTranslationResponse(
            success=success_count > 0,
            results=translation_responses,
            total_count=len(request.texts),
            success_count=success_count
        )
        
        # 记录API响应
        duration_ms = (time.time() - start_time) * 1000
        log_api_response({"status_code": 200, "duration_ms": duration_ms})
        
        return batch_response
    
    except HTTPException:
        raise
    except ValidationError as e:
        logger.warning("批量翻译参数验证失败: {}".format(e))
        raise HTTPException(status_code=400, detail=str(e))
    except TranslationError as e:
        logger.error("批量翻译失败: {}".format(e))
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error("批量翻译异常: {}".format(e))
        raise HTTPException(status_code=500, detail="批量翻译失败: {}".format(str(e)))


# ================================
# 景点服务端点
# ================================

@router.post("/generate-attraction", response_model=AttractionResponse, tags=["景点服务"])
async def generate_attraction_description(
    request: GenerateAttractionRequest,
    agent: TranslatorAgent = Depends(get_translator_agent)
):
    """
    生成景点介绍
    
    AI生成指定景点的专业介绍文案
    """
    start_time = time.time()
    
    try:
        logger.info("生成景点介绍: {}".format(request.attraction_name))
        
        result = agent.generate_attraction_description(
            request.attraction_name,
            request.language
        )
        
        response = AttractionResponse(
            success=result['success'],
            attraction_name=result['attraction_name'],
            generated_description=result.get('generated_description'),
            language=result.get('language'),
            ai_model_used=result.get('model_used'),
            error=result.get('error')
        )
        
        # 记录API响应
        duration_ms = (time.time() - start_time) * 1000
        log_api_response({"status_code": 200, "duration_ms": duration_ms})
        
        return response
        
    except ValidationError as e:
        logger.warning("生成景点介绍参数验证失败: {}".format(e))
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("生成景点介绍失败: {}".format(e))
        raise HTTPException(status_code=500, detail="生成景点介绍失败: {}".format(str(e)))


@router.post("/suggest-attractions", response_model=SuggestionResponse, tags=["景点服务"])
async def suggest_attractions(
    request: SuggestAttractionsRequest,
    agent: TranslatorAgent = Depends(get_translator_agent)
):
    """
    推荐景点
    
    根据地点智能推荐相关的旅游景点
    """
    start_time = time.time()
    
    try:
        logger.info("推荐景点: {}".format(request.location))
        
        result = agent.suggest_attractions(
            request.location,
            request.language
        )
        
        response = SuggestionResponse(
            success=result['success'],
            location=result['location'],
            suggestions=result.get('suggestions'),
            language=result.get('language'),
            ai_model_used=result.get('model_used'),
            error=result.get('error')
        )
        
        # 记录API响应
        duration_ms = (time.time() - start_time) * 1000
        log_api_response({"status_code": 200, "duration_ms": duration_ms})
        
        return response
        
    except ValidationError as e:
        logger.warning("推荐景点参数验证失败: {}".format(e))
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("推荐景点失败: {}".format(e))
        raise HTTPException(status_code=500, detail="推荐景点失败: {}".format(str(e)))


# ================================
# 系统管理端点
# ================================

@router.get("/models", tags=["系统"])
async def list_available_models(agent: TranslatorAgent = Depends(get_translator_agent)):
    """
    获取可用模型列表
    
    返回当前可用的所有翻译模型
    """
    try:
        info = agent.get_system_info()
        api_status = info.get('api_status', {})
        
        return {
            "success": True,
            "models": info['core_translator']['available_models'],
            "total_count": api_status.get('available_models', 0),
            "providers": info['core_translator'].get('providers', [])
        }
    except Exception as e:
        logger.error("获取模型列表失败: {}".format(e))
        raise HTTPException(status_code=500, detail="获取模型列表失败")


@router.get("/languages", tags=["系统"])
async def list_supported_languages():
    """
    获取支持的语言列表
    
    返回翻译智能体支持的所有语言
    """
    return {
        "success": True,
        "languages": [
            {"code": "zh", "name": "中文", "native_name": "中文"},
            {"code": "en", "name": "英文", "native_name": "English"},
            {"code": "auto", "name": "自动检测", "native_name": "Auto Detect"}
        ],
        "total_count": 3
    }


@router.post("/test", tags=["系统"])
async def test_system(agent: TranslatorAgent = Depends(get_translator_agent)):
    """
    系统功能测试
    
    执行完整的系统功能测试
    """
    try:
        logger.info("开始系统测试")
        
        test_results = agent.test_system()
        
        return {
            "success": test_results["overall_status"] == "passed",
            "results": test_results,
            "timestamp": time.time()
        }
    except Exception as e:
        logger.error("系统测试失败: {}".format(e))
        raise HTTPException(status_code=500, detail="系统测试失败: {}".format(str(e)))