from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from database.models import Record, RecordTag, Tag
from .base import BaseRepository

class RecordRepository(BaseRepository[Record]):
    """记录仓储类"""
    
    def __init__(self, db: Session):
        super().__init__(Record, db)
    
    def get_by_user(self, user_id: int, skip: int = 0, limit: int = 100) -> List[Record]:
        """获取用户的记录列表"""
        return (
            self.db.query(Record)
            .filter(Record.user_id == user_id)
            .order_by(Record.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def get_by_source_type(self, user_id: int, source_type: str) -> List[Record]:
        """根据来源类型获取记录"""
        return self.filter_by(user_id=user_id, source_type=source_type)
    
    def search_by_content(self, user_id: int, query: str, limit: int = 20) -> List[Record]:
        """根据内容搜索记录"""
        return (
            self.db.query(Record)
            .filter(
                and_(
                    Record.user_id == user_id,
                    or_(
                        Record.content.ilike(f"%{query}%"),
                        Record.processed_content.ilike(f"%{query}%"),
                        Record.summary.ilike(f"%{query}%")
                    )
                )
            )
            .order_by(Record.created_at.desc())
            .limit(limit)
            .all()
        )
    
    def get_by_tags(self, user_id: int, tags: List[str]) -> List[Record]:
        """根据标签获取记录"""
        return (
            self.db.query(Record)
            .filter(Record.user_id == user_id)
            .filter(Record.tags.overlap(tags))
            .order_by(Record.created_at.desc())
            .all()
        )
    
    def get_by_id(self, record_id: int) -> Optional[Record]:
        """根据ID获取记录"""
        return self.db.query(Record).filter(Record.id == record_id).first()

    def get_by_id_and_user(self, record_id: int, user_id: int) -> Optional[Record]:
        """根据ID和用户ID获取记录"""
        return (
            self.db.query(Record)
            .filter(and_(Record.id == record_id, Record.user_id == user_id))
            .first()
        )
    
    def get_paginated(
        self,
        filters: Dict[str, Any] = None,
        page: int = 1,
        page_size: int = 20,
        search_query: Optional[str] = None,
        tags: Optional[List[str]] = None,
        source_type: Optional[str] = None
    ) -> tuple[List[Record], int]:
        """获取分页记录列表"""
        # 确保filters不为None
        if filters is None:
            filters = {}
        
        query = self.db.query(Record)
        
        # 应用基础过滤器
        for key, value in filters.items():
            query = query.filter(getattr(Record, key) == value)
        
        # 应用搜索查询
        if search_query:
            query = query.filter(
                or_(
                    Record.content.ilike(f"%{search_query}%"),
                    Record.processed_content.ilike(f"%{search_query}%"),
                    Record.summary.ilike(f"%{search_query}%")
                )
            )
        
        # 应用标签过滤
        if tags:
            # 对于SQLite，使用JSON_CONTAINS函数来检查标签
            from sqlalchemy import func
            for tag in tags:
                query = query.filter(func.json_contains(Record.tags, f'"{tag}"'))
        
        # 应用来源类型过滤
        if source_type:
            query = query.filter(Record.source_type == source_type)
        
        # 计算总数
        total_count = query.count()
        
        # 应用分页
        records = (
            query
            .order_by(Record.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        
        # 去重处理
        seen_ids = set()
        unique_records = []
        for record in records:
            if record.id not in seen_ids:
                seen_ids.add(record.id)
                unique_records.append(record)
        
        return unique_records, total_count
    
    def add_tags(self, record_id: int, tag_names: List[str]) -> Record:
        """为记录添加标签"""
        record = self.get_by_id_or_404(record_id)
        
        # 获取或创建标签
        tag_repo = TagRepository(self.db)
        for tag_name in tag_names:
            tag = tag_repo.first_by(name=tag_name)
            if not tag:
                tag = tag_repo.create({"name": tag_name})
            
            # 检查是否已存在关联
            if not self.db.query(RecordTag).filter(
                RecordTag.record_id == record_id,
                RecordTag.tag_id == tag.id
            ).first():
                record_tag = RecordTag(record_id=record_id, tag_id=tag.id)
                self.db.add(record_tag)
        
        self.db.commit()
        self.db.refresh(record)
        return record
    
    def remove_tags(self, record_id: int, tag_names: List[str]) -> Record:
        """为记录移除标签"""
        record = self.get_by_id_or_404(record_id)
        
        tag_repo = TagRepository(self.db)
        for tag_name in tag_names:
            tag = tag_repo.first_by(name=tag_name)
            if tag:
                self.db.query(RecordTag).filter(
                    RecordTag.record_id == record_id,
                    RecordTag.tag_id == tag.id
                ).delete()
        
        self.db.commit()
        self.db.refresh(record)
        return record
    
    def update_embedding_id(self, record_id: int, embedding_id: str) -> Record:
        """更新记录的向量嵌入ID"""
        return self.update(record_id, {"embedding_id": embedding_id})
    
    def get_recent_records(self, user_id: int, days: int = 7) -> List[Record]:
        """获取最近N天的记录"""
        from datetime import datetime, timedelta
        since_date = datetime.utcnow() - timedelta(days=days)
        
        return (
            self.db.query(Record)
            .filter(
                and_(
                    Record.user_id == user_id,
                    Record.created_at >= since_date
                )
            )
            .order_by(Record.created_at.desc())
            .all()
        )

class TagRepository(BaseRepository[Tag]):
    """标签仓储类"""
    
    def __init__(self, db: Session):
        super().__init__(Tag, db)
    
    def get_or_create(self, name: str, **kwargs) -> Tag:
        """获取或创建标签"""
        tag = self.first_by(name=name)
        if not tag:
            tag_data = {"name": name, **kwargs}
            tag = self.create(tag_data)
        return tag
    
    def get_popular_tags(self, limit: int = 10) -> List[Tag]:
        """获取热门标签（按使用次数排序）"""
        return (
            self.db.query(Tag)
            .join(RecordTag, Tag.id == RecordTag.tag_id)
            .group_by(Tag.id)
            .order_by(self.db.func.count(RecordTag.id).desc())
            .limit(limit)
            .all()
        )