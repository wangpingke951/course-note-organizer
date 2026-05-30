from typing import Generic, TypeVar, Optional, Dict, Any, List
from pydantic import BaseModel
from .exceptions import BaseAPIException

T = TypeVar('T')

class ApiResponse(BaseModel, Generic[T]):
    """统一API响应格式"""
    
    success: bool
    message: str = ""
    data: Optional[T] = None
    error: Optional[str] = None
    error_code: Optional[str] = None
    
    @classmethod
    def success_response(cls, data: T = None, message: str = "操作成功") -> "ApiResponse[T]":
        """成功响应"""
        return cls(success=True, message=message, data=data)
    
    @classmethod
    def error_response(cls, error: str, error_code: Optional[str] = None, 
                      message: str = "操作失败", status_code: int = 400) -> "ApiResponse[None]":
        """错误响应"""
        return cls(success=False, message=message, error=error, error_code=error_code)
    
    @classmethod
    def from_exception(cls, exc: BaseAPIException) -> "ApiResponse[None]":
        """从异常创建响应"""
        return cls(
            success=False,
            message=str(exc.detail),
            error=str(exc.detail),
            error_code=getattr(exc, "error_code", None)
        )

class PaginatedResponse(ApiResponse, Generic[T]):
    """分页响应格式"""
    
    total: int
    page: int
    page_size: int
    total_pages: int
    items: List[T]
    
    @classmethod
    def from_paginated_data(
        cls,
        items: List[T],
        total: int,
        page: int,
        page_size: int,
        message: str = "查询成功"
    ) -> "PaginatedResponse[T]":
        """从分页数据创建响应"""
        total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0
        
        # 为前端创建符合期望的数据格式
        data = {
            "records": items,
            "total": total,
            "page": page,
            "pageSize": page_size
        }
        
        return cls(
            success=True,
            message=message,
            data=data,  # 前端期望的数据格式
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
            items=items
        )

# 全局异常处理器
from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
import traceback

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """请求验证异常处理器"""
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"]
        })
    
    return JSONResponse(
        status_code=422,
        content=ApiResponse.error_response(
            error="请求参数验证失败",
            error_code="VALIDATION_ERROR",
            message="请检查请求参数"
        ).dict()
    )

async def api_exception_handler(request: Request, exc: BaseAPIException):
    """API异常处理器"""
    return JSONResponse(
        status_code=exc.status_code,
        content=ApiResponse.from_exception(exc).dict()
    )

async def generic_exception_handler(request: Request, exc: Exception):
    """通用异常处理器"""
    # 记录异常堆栈
    from core.logging import get_logger
    logger = get_logger(__name__)
    logger.error(f"未处理的异常: {str(exc)}", extra={"traceback": traceback.format_exc()})
    
    return JSONResponse(
        status_code=500,
        content=ApiResponse.error_response(
            error="服务器内部错误",
            error_code="INTERNAL_ERROR",
            message="服务器繁忙，请稍后重试"
        ).dict()
    )