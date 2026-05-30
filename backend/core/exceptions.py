from fastapi import HTTPException, status
from typing import Any, Dict, Optional

class BaseAPIException(HTTPException):
    """基础API异常类"""
    
    def __init__(
        self,
        status_code: int,
        detail: Any = None,
        headers: Optional[Dict[str, Any]] = None,
        error_code: Optional[str] = None,
    ):
        super().__init__(status_code=status_code, detail=detail, headers=headers)
        self.error_code = error_code

class BadRequestException(BaseAPIException):
    """400 Bad Request"""
    
    def __init__(self, detail: str = "请求参数错误", error_code: str = "BAD_REQUEST"):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
            error_code=error_code
        )

class UnauthorizedException(BaseAPIException):
    """401 Unauthorized"""
    
    def __init__(self, detail: str = "认证失败", error_code: str = "UNAUTHORIZED"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"},
            error_code=error_code
        )

class ForbiddenException(BaseAPIException):
    """403 Forbidden"""
    
    def __init__(self, detail: str = "权限不足", error_code: str = "FORBIDDEN"):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
            error_code=error_code
        )

class NotFoundException(BaseAPIException):
    """404 Not Found"""
    
    def __init__(self, detail: str = "资源不存在", error_code: str = "NOT_FOUND"):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail,
            error_code=error_code
        )

class ValidationException(BaseAPIException):
    """422 Validation Error"""
    
    def __init__(self, detail: str = "参数验证失败", error_code: str = "VALIDATION_ERROR"):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail,
            error_code=error_code
        )

class ProcessingException(BaseAPIException):
    """500 Processing Error - 处理过程异常"""
    
    def __init__(self, detail: str = "处理过程异常", error_code: str = "PROCESSING_ERROR"):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail,
            error_code=error_code
        )

class ConflictException(BaseAPIException):
    """409 Conflict"""
    
    def __init__(self, detail: str = "资源冲突", error_code: str = "CONFLICT"):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=detail,
            error_code=error_code
        )

class ValidationException(BaseAPIException):
    """422 Unprocessable Entity"""
    
    def __init__(self, detail: str = "数据验证失败", error_code: str = "VALIDATION_ERROR"):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail,
            error_code=error_code
        )

class InternalServerErrorException(BaseAPIException):
    """500 Internal Server Error"""
    
    def __init__(self, detail: str = "服务器内部错误", error_code: str = "INTERNAL_ERROR"):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail,
            error_code=error_code
        )

class ServiceUnavailableException(BaseAPIException):
    """503 Service Unavailable"""
    
    def __init__(self, detail: str = "服务暂时不可用", error_code: str = "SERVICE_UNAVAILABLE"):
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=detail,
            error_code=error_code
        )

# 特定业务异常
class DatabaseException(InternalServerErrorException):
    """数据库异常"""
    
    def __init__(self, detail: str = "数据库操作失败"):
        super().__init__(detail=detail, error_code="DATABASE_ERROR")

class AIProcessingException(InternalServerErrorException):
    """AI处理异常"""
    
    def __init__(self, detail: str = "AI处理失败"):
        super().__init__(detail=detail, error_code="AI_PROCESSING_ERROR")

class FileParseException(BadRequestException):
    """文件解析异常"""
    
    def __init__(self, detail: str = "文件解析失败"):
        super().__init__(detail=detail, error_code="FILE_PARSE_ERROR")