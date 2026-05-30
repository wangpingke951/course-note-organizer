from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from database.models import User
from .base import BaseRepository
from core.security import get_password_hash, verify_password

class UserRepository(BaseRepository[User]):
    """用户仓储类"""
    
    def __init__(self, db: Session):
        super().__init__(User, db)
    
    def get_by_username(self, username: str) -> Optional[User]:
        """根据用户名获取用户"""
        return self.first_by(username=username)
    
    def get_by_email(self, email: str) -> Optional[User]:
        """根据邮箱获取用户"""
        return self.first_by(email=email)
    
    def create_with_password(self, user_data: Dict[str, Any], password: str) -> User:
        """创建用户并设置密码"""
        user_data["hashed_password"] = get_password_hash(password)
        return self.create(user_data)
    
    def authenticate(self, username: str, password: str) -> Optional[User]:
        """用户认证"""
        user = self.get_by_username(username)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user
    
    def update_password(self, user_id: int, new_password: str) -> User:
        """更新用户密码"""
        hashed_password = get_password_hash(new_password)
        return self.update(user_id, {"hashed_password": hashed_password})
    
    def get_active_users(self) -> List[User]:
        """获取活跃用户列表"""
        return self.filter_by(is_active=True)
    
    def deactivate_user(self, user_id: int) -> User:
        """禁用用户"""
        return self.update(user_id, {"is_active": False})
    
    def activate_user(self, user_id: int) -> User:
        """启用用户"""
        return self.update(user_id, {"is_active": True})
    
    def update_preferences(self, user_id: int, preferences: Dict[str, Any]) -> User:
        """更新用户偏好设置"""
        user = self.get_by_id_or_404(user_id)
        current_prefs = user.preferences or {}
        current_prefs.update(preferences)
        return self.update(user_id, {"preferences": current_prefs})