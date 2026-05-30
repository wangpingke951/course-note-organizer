from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from database.models import Note, NoteRecord, Record, NoteTag, Tag
from .base import BaseRepository

class NoteRepository(BaseRepository[Note]):
    """笔记仓储类"""
    
    def __init__(self, db: Session):
        super().__init__(Note, db)
    
    def get_by_user(self, user_id: int, skip: int = 0, limit: int = 100) -> List[Note]:
        """获取用户的笔记列表"""
        return (
            self.db.query(Note)
            .filter(Note.user_id == user_id)
            .order_by(Note.updated_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def get_templates(self) -> List[Note]:
        """获取所有模板"""
        return self.filter_by(is_template=True)
    
    def search_by_content(self, user_id: int, query: str, limit: int = 20) -> List[Note]:
        """根据内容搜索笔记"""
        return (
            self.db.query(Note)
            .filter(
                and_(
                    Note.user_id == user_id,
                    or_(
                        Note.title.ilike(f"%{query}%"),
                        Note.content.ilike(f"%{query}%")
                    )
                )
            )
            .order_by(Note.updated_at.desc())
            .limit(limit)
            .all()
        )
    
    def get_by_category(self, user_id: int, category: str) -> List[Note]:
        """根据分类获取笔记"""
        return self.filter_by(user_id=user_id, category=category)
    
    def add_records(self, note_id: int, record_ids: List[int]) -> Note:
        """为笔记添加记录"""
        note = self.get_by_id_or_404(note_id)
        
        for record_id in record_ids:
            # 检查是否已存在关联
            if not self.db.query(NoteRecord).filter(
                and_(NoteRecord.note_id == note_id, NoteRecord.record_id == record_id)
            ).first():
                note_record = NoteRecord(note_id=note_id, record_id=record_id)
                self.db.add(note_record)
        
        self.db.commit()
        self.db.refresh(note)
        return note
    
    def get_by_id_and_user(self, note_id: int, user_id: int) -> Optional[Note]:
        """根据ID和用户ID获取笔记"""
        return (
            self.db.query(Note)
            .filter(and_(Note.id == note_id, Note.user_id == user_id))
            .first()
        )
    
    def get_paginated(
        self, 
        filters: Dict[str, Any],
        page: int = 1, 
        page_size: int = 20,
        search_query: Optional[str] = None,
        tags: Optional[List[str]] = None,
        category: Optional[str] = None
    ) -> tuple[List[Note], int]:
        """获取分页笔记列表"""
        query = self.db.query(Note)
        
        # 应用基础过滤器
        for key, value in filters.items():
            query = query.filter(getattr(Note, key) == value)
        
        # 应用搜索查询
        if search_query:
            query = query.filter(
                or_(
                    Note.title.ilike(f"%{search_query}%"),
                    Note.content.ilike(f"%{search_query}%")
                )
            )
        
        # 应用标签过滤
        if tags:
            query = query.filter(Note.tags.overlap(tags))
        
        # 应用分类过滤
        if category:
            query = query.filter(Note.category == category)
        
        # 计算总数
        total_count = query.count()
        
        # 应用分页
        notes = (
            query
            .order_by(Note.updated_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        
        return notes, total_count
    
    def get_recent_notes(self, user_id: int, days: int = 7) -> List[Note]:
        """获取最近N天的笔记"""
        from datetime import datetime, timedelta
        since_date = datetime.utcnow() - timedelta(days=days)
        
        return (
            self.db.query(Note)
            .filter(
                and_(
                    Note.user_id == user_id,
                    Note.created_at >= since_date
                )
            )
            .order_by(Note.created_at.desc())
            .all()
        )
        """为笔记添加记录关联"""
        note = self.get_by_id_or_404(note_id)
        
        for record_id in record_ids:
            # 检查是否已存在关联
            if not self.db.query(NoteRecord).filter(
                NoteRecord.note_id == note_id,
                NoteRecord.record_id == record_id
            ).first():
                note_record = NoteRecord(note_id=note_id, record_id=record_id)
                self.db.add(note_record)
        
        self.db.commit()
        self.db.refresh(note)
        return note
    
    def remove_records(self, note_id: int, record_ids: List[int]) -> Note:
        """为笔记移除记录关联"""
        note = self.get_by_id_or_404(note_id)
        
        self.db.query(NoteRecord).filter(
            NoteRecord.note_id == note_id,
            NoteRecord.record_id.in_(record_ids)
        ).delete()
        
        self.db.commit()
        self.db.refresh(note)
        return note
    
    def get_related_records(self, note_id: int) -> List[Record]:
        """获取笔记关联的记录"""
        return (
            self.db.query(Record)
            .join(NoteRecord, Record.id == NoteRecord.record_id)
            .filter(NoteRecord.note_id == note_id)
            .order_by(Record.created_at.desc())
            .all()
        )
    
    def add_tags(self, note_id: int, tag_names: List[str]) -> Note:
        """为笔记添加标签"""
        note = self.get_by_id_or_404(note_id)
        
        # 获取或创建标签
        tag_repo = TagRepository(self.db)
        for tag_name in tag_names:
            tag = tag_repo.first_by(name=tag_name)
            if not tag:
                tag = tag_repo.create({"name": tag_name})
            
            # 检查是否已存在关联
            if not self.db.query(NoteTag).filter(
                NoteTag.note_id == note_id,
                NoteTag.tag_id == tag.id
            ).first():
                note_tag = NoteTag(note_id=note_id, tag_id=tag.id)
                self.db.add(note_tag)
        
        self.db.commit()
        self.db.refresh(note)
        return note
    
    def remove_tags(self, note_id: int, tag_names: List[str]) -> Note:
        """为笔记移除标签"""
        note = self.get_by_id_or_404(note_id)
        
        tag_repo = TagRepository(self.db)
        for tag_name in tag_names:
            tag = tag_repo.first_by(name=tag_name)
            if tag:
                self.db.query(NoteTag).filter(
                    NoteTag.note_id == note_id,
                    NoteTag.tag_id == tag.id
                ).delete()
        
        self.db.commit()
        self.db.refresh(note)
        return note
    
    def create_from_template(self, user_id: int, template_id: int, data: Dict[str, Any]) -> Note:
        """根据模板创建笔记"""
        template = self.get_by_id_or_404(template_id)
        if not template.is_template:
            raise ValueError("指定的笔记不是模板")
        
        # 基于模板创建新笔记
        note_data = {
            "user_id": user_id,
            "title": data.get("title", template.title),
            "content": data.get("content", template.content),
            "category": data.get("category", template.category),
            "tags": data.get("tags", template.tags)
        }
        
        return self.create(note_data)

class NoteRecordRepository(BaseRepository[NoteRecord]):
    """笔记-记录关联仓储类"""
    
    def __init__(self, db: Session):
        super().__init__(NoteRecord, db)
    
    def get_by_note(self, note_id: int) -> List[NoteRecord]:
        """获取笔记的所有记录关联"""
        return self.filter_by(note_id=note_id)
    
    def get_by_record(self, record_id: int) -> List[NoteRecord]:
        """获取记录的所有笔记关联"""
        return self.filter_by(record_id=record_id)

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
        # 统计笔记标签使用次数
        note_tags_count = (
            self.db.query(Tag.id, self.db.func.count(NoteTag.id).label("count"))
            .join(NoteTag, Tag.id == NoteTag.tag_id)
            .group_by(Tag.id)
            .subquery()
        )
        
        # 统计记录标签使用次数
        record_tags_count = (
            self.db.query(Tag.id, self.db.func.count(RecordTag.id).label("count"))
            .join(RecordTag, Tag.id == RecordTag.tag_id)
            .group_by(Tag.id)
            .subquery()
        )
        
        return (
            self.db.query(Tag)
            .outerjoin(note_tags_count, Tag.id == note_tags_count.c.id)
            .outerjoin(record_tags_count, Tag.id == record_tags_count.c.id)
            .order_by(
                (self.db.func.coalesce(note_tags_count.c.count, 0) + 
                 self.db.func.coalesce(record_tags_count.c.count, 0)).desc()
            )
            .limit(limit)
            .all()
        )