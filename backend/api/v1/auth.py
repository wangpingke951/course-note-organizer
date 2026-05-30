from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime, timedelta
from typing import Optional
import jwt

from database.session import get_db
from core.config import settings
from core.security import verify_password

router = APIRouter()
security = HTTPBearer()

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user_id: int
    username: str

class RegisterRequest(BaseModel):
    username: str
    password: str
    email: Optional[str] = None
    display_name: Optional[str] = None

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """创建JWT访问令牌"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

@router.post("/auth/login", summary="用户登录", tags=["认证"])
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    """用户登录接口，返回JWT令牌"""
    # 本地应用使用简单的认证逻辑
    # 如果用户名和密码都是 "admin"，则直接通过
    if request.username == "admin" and request.password == "admin":
        access_token = create_access_token(
            data={"sub": "1", "username": "admin"}
        )
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user_id=1,
            username="admin"
        )
    
    # 否则检查数据库中的用户
    from repositories.user_repository import UserRepository
    user_repo = UserRepository(db)
    user = user_repo.get_by_username(request.username)
    
    if not user or not verify_password(request.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )
    
    access_token = create_access_token(
        data={"sub": str(user.id), "username": user.username}
    )
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user_id=user.id,
        username=user.username
    )

@router.post("/auth/register", summary="用户注册", tags=["认证"])
async def register(request: RegisterRequest, db: Session = Depends(get_db)):
    """用户注册接口"""
    from repositories.user_repository import UserRepository
    user_repo = UserRepository(db)
    
    # 检查用户名是否已存在
    existing_user = user_repo.get_by_username(request.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )
    
    # 创建新用户
    user_data = {
        "username": request.username,
        "password": request.password,
        "email": request.email,
        "display_name": request.display_name or request.username
    }
    
    new_user = user_repo.create(user_data)
    
    # 生成令牌
    access_token = create_access_token(
        data={"sub": str(new_user.id), "username": new_user.username}
    )
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user_id=new_user.id,
        username=new_user.username
    )

@router.get("/auth/me", summary="获取当前用户信息", tags=["认证"])
async def get_current_user_info(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """获取当前登录用户的信息"""
    token = credentials.credentials
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id = payload.get("sub")
        username = payload.get("username")
        return {
            "user_id": int(user_id),
            "username": username
        }
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭据"
        )
