from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError

from core.config import settings
from core.logging import get_logger
from core.exceptions import BaseAPIException
from core.response import (
    validation_exception_handler,
    api_exception_handler,
    generic_exception_handler,
)

# 加载环境变量
load_dotenv()

# 设置日志
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时的初始化逻辑
    logger.info(f"应用启动: {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"调试模式: {settings.DEBUG}")
    logger.info(f"数据库URL: {settings.DATABASE_URL}")

    # 初始化数据库
    try:
        from database.session import init_db

        init_db()
        logger.info("数据库初始化完成")
    except Exception as e:
        logger.error(f"数据库初始化失败: {str(e)}")
        raise

    yield

    # 关闭时的清理逻辑
    logger.info("应用关闭中...")


# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="基于文本分类的课程笔记自动整理系统后端API",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    lifespan=lifespan,
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制来源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册异常处理器
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(BaseAPIException, api_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)


# 注册API路由
@app.get("/")
async def root():
    """根端点，提供API基本信息"""
    return {
        "message": "欢迎使用课程笔记自动整理系统后端API",
        "version": app.version,
        "docs_url": "/docs",
        "redoc_url": "/redoc",
        "health_check": "/health",
        "status": "运行正常",
    }


@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "healthy",
        "timestamp": __import__("datetime").datetime.utcnow().isoformat(),
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


@app.get("/config")
async def get_config():
    """获取配置信息（仅调试模式可用）"""
    if not settings.DEBUG:
        from core.exceptions import ForbiddenException

        raise ForbiddenException(detail="仅调试模式下可访问配置信息")

    return {
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "debug": settings.DEBUG,
        "database_url": settings.DATABASE_URL,
        "log_level": settings.LOG_LEVEL,
    }


# 导入API路由
from api.v1 import (
    auth,
    records,
    notes,
    parse,
    embedding,
    ai,
    search,
    organize,
    export,
    sync,
    health,
    tags,
    dashboard,
    classification,
)

# 注册API路由
app.include_router(auth.router, prefix="/api/v1", tags=["认证"])
app.include_router(records.router, prefix="/api/v1", tags=["记录管理"])
app.include_router(notes.router, prefix="/api/v1", tags=["笔记管理"])
app.include_router(parse.router, prefix="/api/v1", tags=["解析服务"])
app.include_router(embedding.router, prefix="/api/v1", tags=["嵌入服务"])
app.include_router(ai.router, prefix="/api/v1", tags=["AI智能组织"])
app.include_router(search.router, prefix="/api/v1", tags=["检索服务"])
app.include_router(organize.router, prefix="/api/v1", tags=["智能整理"])
app.include_router(export.router, prefix="/api/v1", tags=["导出服务"])
app.include_router(sync.router, prefix="/api/v1", tags=["同步服务"])
app.include_router(health.router, prefix="/api/v1", tags=["健康检查"])
app.include_router(tags.router, prefix="/api/v1", tags=["标签管理"])
app.include_router(dashboard.router, prefix="/api/v1", tags=["仪表盘"])
app.include_router(classification.router, prefix="/api/v1", tags=["分类服务"])

if __name__ == "__main__":
    import uvicorn

    logger.info(f"启动服务器: http://0.0.0.0:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info", reload=settings.DEBUG)
