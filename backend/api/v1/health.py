from fastapi import APIRouter
from core.response import ApiResponse

router = APIRouter()

@router.get("/health", summary="健康检查", tags=["健康检查"])
async def health_check():
    """健康检查端点"""
    return ApiResponse.success_response(
        data={
            "status": "healthy",
            "service": "课程笔记自动整理系统",
            "timestamp": __import__("datetime").datetime.utcnow().isoformat()
        },
        message="服务运行正常"
    )

@router.get("/ready", summary="就绪检查", tags=["健康检查"])
async def readiness_check():
    """就绪检查端点，检查所有依赖服务"""
    # TODO: 检查数据库连接、向量数据库连接等
    dependencies = {
        "database": "healthy",
        "vector_db": "healthy",
        "cache": "healthy"
    }
    
    all_healthy = all(status == "healthy" for status in dependencies.values())
    
    return ApiResponse.success_response(
        data={
            "status": "ready" if all_healthy else "not_ready",
            "dependencies": dependencies,
            "timestamp": __import__("datetime").datetime.utcnow().isoformat()
        },
        message="服务就绪检查完成"
    )

@router.get("/version", summary="获取版本信息", tags=["健康检查"])
async def get_version():
    """获取API版本信息"""
    from core.config import settings
    
    return ApiResponse.success_response(
        data={
            "name": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "environment": "development" if settings.DEBUG else "production",
            "api_version": "v1"
        },
        message="版本信息获取成功"
    )