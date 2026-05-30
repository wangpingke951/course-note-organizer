from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from repositories.user_repository import UserRepository
from core.security import generate_tokens
from core.exceptions import BadRequestException, ConflictException

class UserService:
    """用户服务类"""
    
    def __init__(self, db: Session):
        self.user_repo = UserRepository(db)
    
    def register_user(
        self, 
        username: str, 
        email: str, 
        password: str, 
        **kwargs
    ) -> Dict[str, Any]:
        """用户注册"""
        # 检查用户名是否已存在
        if self.user_repo.get_by_username(username):
            raise ConflictException(detail="用户名已存在")
        
        # 检查邮箱是否已存在
        if self.user_repo.get_by_email(email):
            raise ConflictException(detail="邮箱已存在")
        
        # 创建用户
        user_data = {
            "username": username,
            "email": email,
            **kwargs
        }
        user = self.user_repo.create_with_password(user_data, password)
        
        # 生成令牌
        tokens = generate_tokens(str(user.id))
        
        return {
            "user": user.to_dict(),
            "tokens": tokens
        }
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """用户认证"""
        user = self.user_repo.authenticate(username, password)
        if not user:
            return None
        
        # 生成令牌
        tokens = generate_tokens(str(user.id))
        
        return {
            "user": user.to_dict(),
            "tokens": tokens
        }
    
    def get_user_profile(self, user_id: int) -> Dict[str, Any]:
        """获取用户资料"""
        user = self.user_repo.get_by_id_or_404(user_id)
        return user.to_dict()
    
    def update_user_profile(self, user_id: int, updates: Dict[str, Any]) -> Dict[str, Any]:
        """更新用户资料"""
        # 不允许修改的字段
        protected_fields = {"id", "created_at", "updated_at", "hashed_password"}
        filtered_updates = {
            k: v for k, v in updates.items() 
            if k not in protected_fields
        }
        
        # 检查用户名和邮箱的唯一性
        if "username" in filtered_updates:
            existing_user = self.user_repo.get_by_username(filtered_updates["username"])
            if existing_user and existing_user.id != user_id:
                raise ConflictException(detail="用户名已存在")
        
        if "email" in filtered_updates:
            existing_user = self.user_repo.get_by_email(filtered_updates["email"])
            if existing_user and existing_user.id != user_id:
                raise ConflictException(detail="邮箱已存在")
        
        user = self.user_repo.update(user_id, filtered_updates)
        return user.to_dict()
    
    def change_password(self, user_id: int, old_password: str, new_password: str) -> bool:
        """修改密码"""
        user = self.user_repo.get_by_id_or_404(user_id)
        
        # 验证旧密码
        from core.security import verify_password
        if not verify_password(old_password, user.hashed_password):
            raise BadRequestException(detail="旧密码错误")
        
        # 更新密码
        self.user_repo.update_password(user_id, new_password)
        return True
    
    def update_preferences(self, user_id: int, preferences: Dict[str, Any]) -> Dict[str, Any]:
        """更新用户偏好设置"""
        user = self.user_repo.update_preferences(user_id, preferences)
        return user.to_dict()
    
    def deactivate_user(self, user_id: int) -> Dict[str, Any]:
        """禁用用户"""
        user = self.user_repo.deactivate_user(user_id)
        return user.to_dict()
    
    def activate_user(self, user_id: int) -> Dict[str, Any]:
        """启用用户"""
        user = self.user_repo.activate_user(user_id)
        return user.to_dict()
    
    def get_user_stats(self, user_id: int) -> Dict[str, Any]:
        """获取用户统计信息"""
        from repositories.record_repository import RecordRepository
        from repositories.note_repository import NoteRepository
        
        record_repo = RecordRepository(self.user_repo.db)
        note_repo = NoteRepository(self.user_repo.db)
        
        # 统计记录数量
        records_count = len(record_repo.get_by_user(user_id, limit=100000))
        
        # 统计笔记数量
        notes_count = len(note_repo.get_by_user(user_id, limit=100000))
        
        # 统计按来源类型的记录分布
        source_types = ["screenshot", "url", "file", "voice"]
        source_stats = {}
        for source_type in source_types:
            count = len(record_repo.get_by_source_type(user_id, source_type))
            source_stats[source_type] = count
        
        return {
            "records_count": records_count,
            "notes_count": notes_count,
            "source_stats": source_stats,
            "total_size": records_count + notes_count  # 简化计算
        }