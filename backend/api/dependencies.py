from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from database.session import get_db
from core.security import verify_token
from core.exceptions import UnauthorizedException

security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """获取当前用户（依赖注入）"""
    token = credentials.credentials
    payload = verify_token(token)
    
    if payload is None:
        raise UnauthorizedException(detail="无效的认证凭据")
    
    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedException(detail="无效的认证凭据")
    
    return {"user_id": user_id}

async def get_current_active_user(current_user: dict = Depends(get_current_user)):
    """获取当前活跃用户"""
    return current_user

async def get_current_admin_user(current_user: dict = Depends(get_current_user)):
    """获取当前管理员用户"""
    return current_user
