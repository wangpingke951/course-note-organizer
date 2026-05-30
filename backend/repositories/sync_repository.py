from typing import List, Dict, Any
from sqlalchemy.orm import Session
from database.models import SyncHistory
from .base import BaseRepository

class SyncHistoryRepository(BaseRepository[SyncHistory]):
    """同步历史仓储类"""
    
    def __init__(self, db: Session):
        super().__init__(SyncHistory, db)
    
    def get_recent_syncs(self, sync_type: str = None, limit: int = 10) -> List[SyncHistory]:
        """获取最近的同步记录"""
        query = self.db.query(SyncHistory)
        if sync_type:
            query = query.filter(SyncHistory.sync_type == sync_type)
        
        return (
            query
            .order_by(SyncHistory.created_at.desc())
            .limit(limit)
            .all()
        )
    
    def get_successful_syncs(self, sync_type: str = None) -> List[SyncHistory]:
        """获取成功的同步记录"""
        query = self.db.query(SyncHistory).filter(SyncHistory.status == "success")
        if sync_type:
            query = query.filter(SyncHistory.sync_type == sync_type)
        
        return query.order_by(SyncHistory.created_at.desc()).all()
    
    def get_failed_syncs(self, sync_type: str = None) -> List[SyncHistory]:
        """获取失败的同步记录"""
        query = self.db.query(SyncHistory).filter(SyncHistory.status == "failed")
        if sync_type:
            query = query.filter(SyncHistory.sync_type == sync_type)
        
        return query.order_by(SyncHistory.created_at.desc()).all()
    
    def log_sync_attempt(
        self, 
        sync_type: str, 
        action: str, 
        status: str, 
        details: Dict[str, Any] = None,
        file_count: int = 0,
        total_size: int = 0,
        error_message: str = None
    ) -> SyncHistory:
        """记录同步尝试"""
        sync_data = {
            "sync_type": sync_type,
            "action": action,
            "status": status,
            "details": details or {},
            "file_count": file_count,
            "total_size": total_size,
            "error_message": error_message
        }
        
        return self.create(sync_data)
    
    def get_sync_stats(self) -> Dict[str, Any]:
        """获取同步统计信息"""
        # 按类型统计
        type_stats = (
            self.db.query(
                SyncHistory.sync_type,
                self.db.func.count(SyncHistory.id).label("total"),
                self.db.func.sum(self.db.case((SyncHistory.status == "success", 1), else_=0)).label("success"),
                self.db.func.sum(self.db.case((SyncHistory.status == "failed", 1), else_=0)).label("failed")
            )
            .group_by(SyncHistory.sync_type)
            .all()
        )
        
        # 总体统计
        total_stats = (
            self.db.query(
                self.db.func.count(SyncHistory.id).label("total"),
                self.db.func.sum(self.db.case((SyncHistory.status == "success", 1), else_=0)).label("success"),
                self.db.func.sum(SyncHistory.file_count).label("total_files"),
                self.db.func.sum(SyncHistory.total_size).label("total_size")
            )
            .first()
        )
        
        return {
            "by_type": {
                stat.sync_type: {
                    "total": stat.total,
                    "success": stat.success,
                    "failed": stat.failed,
                    "success_rate": round(stat.success / stat.total * 100, 2) if stat.total > 0 else 0
                }
                for stat in type_stats
            },
            "overall": {
                "total": total_stats.total or 0,
                "success": total_stats.success or 0,
                "total_files": total_stats.total_files or 0,
                "total_size": total_stats.total_size or 0,
                "success_rate": round(total_stats.success / total_stats.total * 100, 2) if total_stats.total and total_stats.total > 0 else 0
            }
        }