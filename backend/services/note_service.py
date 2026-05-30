import logging
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from database.models import Note, NoteRecord, Record
from repositories.note_repository import NoteRepository
from repositories.record_repository import RecordRepository
from core.exceptions import NotFoundException, ValidationException

logger = logging.getLogger(__name__)

class NoteService:
    """笔记管理服务类"""
    
    def __init__(self, db: Session):
        self.db = db
        self.note_repo = NoteRepository(db)
        self.record_repo = RecordRepository(db)
    
    def create_note(
        self,
        user_id: int,
        title: str,
        content: str,
        category: Optional[str] = None,
        tags: Optional[List[str]] = None,
        is_template: bool = False,
        template_schema: Optional[Dict[str, Any]] = None,
        record_ids: Optional[List[int]] = None
    ) -> Dict[str, Any]:
        """创建新笔记"""
        try:
            # 验证输入参数
            if not title or len(title.strip()) == 0:
                raise ValidationException("笔记标题不能为空")
            
            if not content or len(content.strip()) == 0:
                raise ValidationException("笔记内容不能为空")

            # 未提供分类时自动检测
            if not category and content.strip():
                try:
                    from services.classification_service import ClassificationService
                    classifier = ClassificationService()
                    result = classifier.classify(content)
                    if result:
                        category = result["category"]
                        logger.info(
                            "自动分类: %s (置信度: %.4f)",
                            category, result["confidence"],
                        )
                except Exception as cls_err:
                    logger.warning("自动分类失败（将保持未分类）: %s", cls_err)

            # 创建笔记
            note_data = {
                "user_id": user_id,
                "title": title.strip(),
                "content": content.strip(),
                "category": category,
                "tags": tags or [],
                "is_template": is_template,
                "template_schema": template_schema or {}
            }
            
            note = self.note_repo.create(note_data)
            
            # 关联记录（如果提供了记录ID）
            if record_ids:
                self._link_records_to_note(note.id, record_ids, user_id)
            
            logger.info(f"笔记创建成功: ID={note.id}, 用户ID={user_id}, 标题={title}")
            
            return {
                "id": note.id,
                "user_id": note.user_id,
                "title": note.title,
                "content": note.content,
                "category": note.category,
                "tags": note.tags,
                "is_template": note.is_template,
                "created_at": note.created_at.isoformat(),
                "updated_at": note.updated_at.isoformat(),
                "linked_records_count": len(record_ids) if record_ids else 0
            }
            
        except Exception as e:
            logger.error(f"创建笔记失败: {str(e)}")
            raise
    
    def get_note(self, note_id: int, user_id: int) -> Dict[str, Any]:
        """获取笔记详情"""
        note = self.note_repo.get_by_id_and_user(note_id, user_id)
        if not note:
            raise NotFoundException(f"笔记不存在: ID={note_id}")
        
        # 获取关联的记录信息
        linked_records = self._get_linked_records(note_id)
        
        return {
            "id": note.id,
            "user_id": note.user_id,
            "title": note.title,
            "content": note.content,
            "category": note.category,
            "tags": note.tags,
            "is_template": note.is_template,
            "template_schema": note.template_schema,
            "created_at": note.created_at.isoformat(),
            "updated_at": note.updated_at.isoformat(),
            "linked_records": linked_records
        }
    
    def get_user_notes(
        self,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
        category: Optional[str] = None,
        tags: Optional[List[str]] = None,
        search_query: Optional[str] = None
    ) -> Dict[str, Any]:
        """获取用户的笔记列表"""
        try:
            filters = {"user_id": user_id}
            
            notes, total_count = self.note_repo.get_paginated(
                filters=filters,
                page=page,
                page_size=page_size,
                search_query=search_query,
                tags=tags,
                category=category
            )
            
            # 格式化笔记列表
            note_list = []
            for note in notes:
                note_list.append({
                    "id": note.id,
                    "title": note.title,
                    "content_preview": self._get_content_preview(note.content),
                    "category": note.category,
                    "tags": note.tags,
                    "created_at": note.created_at.isoformat(),
                    "updated_at": note.updated_at.isoformat(),
                    "linked_records_count": self._get_linked_records_count(note.id)
                })
            
            return {
                "notes": note_list,
                "pagination": {
                    "page": page,
                    "page_size": page_size,
                    "total_count": total_count,
                    "total_pages": (total_count + page_size - 1) // page_size
                }
            }
            
        except Exception as e:
            logger.error(f"获取笔记列表失败: {str(e)}")
            raise
    
    def update_note(
        self,
        note_id: int,
        user_id: int,
        updates: Dict[str, Any]
    ) -> Dict[str, Any]:
        """更新笔记"""
        try:
            # 验证笔记存在且属于用户
            note = self.note_repo.get_by_id_and_user(note_id, user_id)
            if not note:
                raise NotFoundException(f"笔记不存在: ID={note_id}")
            
            # 过滤允许更新的字段
            allowed_fields = {
                "title", "content", "category", "tags", 
                "is_template", "template_schema"
            }
            
            valid_updates = {}
            for key, value in updates.items():
                if key in allowed_fields:
                    if key == "title" and (not value or len(value.strip()) == 0):
                        raise ValidationException("笔记标题不能为空")
                    if key == "content" and (not value or len(value.strip()) == 0):
                        raise ValidationException("笔记内容不能为空")
                    valid_updates[key] = value
            
            if not valid_updates:
                raise ValidationException("没有有效的更新字段")
            
            # 更新笔记
            updated_note = self.note_repo.update(note_id, valid_updates)
            
            logger.info(f"笔记更新成功: ID={note_id}, 用户ID={user_id}")
            
            return {
                "id": updated_note.id,
                "user_id": updated_note.user_id,
                "title": updated_note.title,
                "content": updated_note.content,
                "category": updated_note.category,
                "tags": updated_note.tags,
                "is_template": updated_note.is_template,
                "updated_at": updated_note.updated_at.isoformat()
            }
            
        except Exception as e:
            logger.error(f"更新笔记失败: {str(e)}")
            raise
    
    def delete_note(self, note_id: int, user_id: int) -> bool:
        """删除笔记"""
        try:
            # 验证笔记存在且属于用户
            note = self.note_repo.get_by_id_and_user(note_id, user_id)
            if not note:
                raise NotFoundException(f"笔记不存在: ID={note_id}")
            
            # 删除关联记录
            self._delete_note_records(note_id)
            
            # 删除笔记
            self.note_repo.delete(note_id)
            
            logger.info(f"笔记删除成功: ID={note_id}, 用户ID={user_id}")
            return True
            
        except Exception as e:
            logger.error(f"删除笔记失败: {str(e)}")
            raise
    
    def link_records_to_note(
        self,
        note_id: int,
        user_id: int,
        record_ids: List[int]
    ) -> Dict[str, Any]:
        """将记录关联到笔记"""
        try:
            # 验证笔记存在且属于用户
            note = self.note_repo.get_by_id_and_user(note_id, user_id)
            if not note:
                raise NotFoundException(f"笔记不存在: ID={note_id}")
            
            # 验证记录存在且属于用户
            valid_record_ids = []
            for record_id in record_ids:
                record = self.record_repo.get_by_id_and_user(record_id, user_id)
                if record:
                    valid_record_ids.append(record_id)
            
            if not valid_record_ids:
                raise ValidationException("没有有效的记录ID")
            
            # 关联记录
            self._link_records_to_note(note_id, valid_record_ids, user_id)
            
            logger.info(f"记录关联成功: 笔记ID={note_id}, 记录数量={len(valid_record_ids)}")
            
            return {
                "note_id": note_id,
                "linked_records_count": len(valid_record_ids),
                "total_linked_records": self._get_linked_records_count(note_id)
            }
            
        except Exception as e:
            logger.error(f"关联记录失败: {str(e)}")
            raise
    
    def unlink_records_from_note(
        self,
        note_id: int,
        user_id: int,
        record_ids: List[int]
    ) -> Dict[str, Any]:
        """从笔记中取消关联记录"""
        try:
            # 验证笔记存在且属于用户
            note = self.note_repo.get_by_id_and_user(note_id, user_id)
            if not note:
                raise NotFoundException(f"笔记不存在: ID={note_id}")
            
            # 取消关联记录
            self._unlink_records_from_note(note_id, record_ids)
            
            logger.info(f"记录取消关联成功: 笔记ID={note_id}, 记录数量={len(record_ids)}")
            
            return {
                "note_id": note_id,
                "unlinked_records_count": len(record_ids),
                "total_linked_records": self._get_linked_records_count(note_id)
            }
            
        except Exception as e:
            logger.error(f"取消关联记录失败: {str(e)}")
            raise
    
    def get_note_statistics(self, user_id: int) -> Dict[str, Any]:
        """获取笔记统计信息"""
        try:
            # 获取用户的所有笔记
            notes = self.note_repo.get_by_user(user_id, limit=1000)
            
            # 统计信息
            total_notes = len(notes)
            
            # 分类统计
            category_distribution = {}
            for note in notes:
                category = note.category or "未分类"
                category_distribution[category] = category_distribution.get(category, 0) + 1
            
            # 标签统计
            tags_summary = self._get_tags_summary(notes)
            
            # 最近活动
            recent_activity = self._get_recent_activity(notes)
            
            # 模板统计
            template_count = sum(1 for note in notes if note.is_template)
            
            return {
                "total_notes": total_notes,
                "category_distribution": category_distribution,
                "tags_summary": tags_summary,
                "recent_activity": recent_activity,
                "template_count": template_count,
                "regular_note_count": total_notes - template_count
            }
            
        except Exception as e:
            logger.error(f"获取笔记统计失败: {str(e)}")
            raise
    
    def _link_records_to_note(self, note_id: int, record_ids: List[int], user_id: int):
        """内部方法：关联记录到笔记"""
        for record_id in record_ids:
            # 检查是否已存在关联
            existing_link = self.db.query(NoteRecord).filter(
                and_(NoteRecord.note_id == note_id, NoteRecord.record_id == record_id)
            ).first()
            
            if not existing_link:
                # 创建新的关联
                note_record = NoteRecord(
                    note_id=note_id,
                    record_id=record_id,
                    citation_info={"linked_at": "auto"}
                )
                self.db.add(note_record)
        
        self.db.commit()
    
    def _unlink_records_from_note(self, note_id: int, record_ids: List[int]):
        """内部方法：从笔记中取消关联记录"""
        self.db.query(NoteRecord).filter(
            and_(
                NoteRecord.note_id == note_id,
                NoteRecord.record_id.in_(record_ids)
            )
        ).delete()
        self.db.commit()
    
    def _delete_note_records(self, note_id: int):
        """内部方法：删除笔记的所有关联记录"""
        self.db.query(NoteRecord).filter(NoteRecord.note_id == note_id).delete()
        self.db.commit()
    
    def _get_linked_records(self, note_id: int) -> List[Dict[str, Any]]:
        """内部方法：获取关联的记录信息"""
        note_records = self.db.query(NoteRecord).filter(
            NoteRecord.note_id == note_id
        ).all()
        
        linked_records = []
        for nr in note_records:
            record = self.record_repo.get_by_id(nr.record_id)
            if record:
                linked_records.append({
                    "record_id": record.id,
                    "source_type": record.source_type,
                    "content_preview": self._get_content_preview(record.content, 100),
                    "summary": record.summary,
                    "citation_info": nr.citation_info
                })
        
        return linked_records
    
    def _get_linked_records_count(self, note_id: int) -> int:
        """内部方法：获取关联记录数量"""
        return self.db.query(NoteRecord).filter(NoteRecord.note_id == note_id).count()
    
    def _get_content_preview(self, content: str, max_length: int = 150) -> str:
        """内部方法：获取内容预览"""
        if not content:
            return ""
        
        # 去除Markdown标记
        import re
        clean_content = re.sub(r'[#*_`\[\]]', '', content)
        
        if len(clean_content) <= max_length:
            return clean_content.strip()
        
        return clean_content[:max_length].strip() + "..."
    
    def _get_tags_summary(self, notes: List[Note]) -> Dict[str, Any]:
        """内部方法：获取标签统计"""
        all_tags = []
        for note in notes:
            if note.tags:
                all_tags.extend(note.tags)
        
        # 统计标签频率
        from collections import Counter
        tag_counts = Counter(all_tags)
        
        return {
            "total_unique_tags": len(tag_counts),
            "top_tags": [{"tag": tag, "count": count} for tag, count in tag_counts.most_common(10)]
        }
    
    def _get_recent_activity(self, notes: List[Note]) -> Dict[str, Any]:
        """内部方法：获取最近活动"""
        from datetime import datetime, timedelta
        
        if not notes:
            return {"last_7_days": 0, "last_30_days": 0}
        
        now = datetime.utcnow()
        last_7_days = now - timedelta(days=7)
        last_30_days = now - timedelta(days=30)
        
        recent_7_days = sum(1 for note in notes if note.created_at >= last_7_days)
        recent_30_days = sum(1 for note in notes if note.created_at >= last_30_days)
        
        return {
            "last_7_days": recent_7_days,
            "last_30_days": recent_30_days
        }