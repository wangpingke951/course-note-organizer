from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_
from repositories.record_repository import RecordRepository
from services.embedding_service import EmbeddingService
from core.logging import get_logger

logger = get_logger(__name__)

class RecordService:
    """记录管理服务类"""
    
    def __init__(self, db: Session):
        self.db = db
        self.record_repo = RecordRepository(db)
        self.embedding_service = EmbeddingService(db)
    
    def create_record(
        self, 
        user_id: int, 
        source_type: str, 
        content: str, 
        summary: Optional[str] = None, 
        tags: Optional[List[str]] = None, 
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """创建新记录"""
        try:
            # 验证输入参数
            if not content or len(content.strip()) == 0:
                raise ValueError("记录内容不能为空")
            
            if source_type not in ["text", "screenshot", "url", "file", "voice", "image", "audio"]:
                raise ValueError(f"不支持的来源类型: {source_type}")
            
            # 检查是否存在相同内容的记录（防止重复创建）
            existing_record = self.record_repo.first_by(
                user_id=user_id,
                content=content.strip()
            )
            
            if existing_record:
                logger.info(f"记录已存在，返回现有记录: ID={existing_record.id}")
                return {
                    "id": existing_record.id,
                    "user_id": existing_record.user_id,
                    "title": existing_record.summary or "未命名记录",
                    "sourceType": existing_record.source_type,
                    "content": existing_record.content,
                    "summary": existing_record.summary,
                    "tags": existing_record.tags,
                    "createdAt": existing_record.created_at.isoformat(),
                    "embedding_status": "completed" if existing_record.embedding_id else "processing"
                }
            
            # 创建记录
            record_data = {
                "user_id": user_id,
                "source_type": source_type,
                "content": content.strip(),
                "summary": summary,
                "tags": tags or [],
                "record_metadata": metadata or {}
            }
            
            record = self.record_repo.create(record_data)
            
            # 异步处理嵌入向量（不阻塞响应）
            self._process_embedding_async(record.id)
            
            logger.info(f"记录创建成功: ID={record.id}, 用户ID={user_id}, 来源类型={source_type}")
            
            return {
                "id": record.id,
                "user_id": record.user_id,
                "title": record.summary or "未命名记录",  # 使用summary作为title
                "sourceType": record.source_type,
                "content": record.content,
                "summary": record.summary,
                "tags": record.tags,
                "createdAt": record.created_at.isoformat(),
                "embedding_status": "processing"
            }
            
        except Exception as e:
            logger.error(f"创建记录失败: {str(e)}")
            raise
    
    def _process_embedding_async(self, record_id: int):
        """异步处理嵌入向量"""
        try:
            # 在实际应用中，这里应该使用任务队列（如Celery）
            # 这里简化实现，直接同步处理
            result = self.embedding_service.process_record_embedding(record_id)
            
            if result["status"] == "success":
                logger.info(f"记录 {record_id} 嵌入向量处理完成")
            else:
                logger.warning(f"记录 {record_id} 嵌入向量处理状态: {result['status']}")
                
        except Exception as e:
            logger.error(f"异步处理嵌入向量失败: {str(e)}")
    
    def get_record(self, record_id: int, user_id: int) -> Optional[Dict[str, Any]]:
        """获取单个记录"""
        try:
            record = self.record_repo.get_by_id_and_user(record_id, user_id)
            
            if not record:
                return None
            
            return self._format_record_response(record)
            
        except Exception as e:
            logger.error(f"获取记录失败: {str(e)}")
            raise
    
    def get_user_records(
        self, 
        user_id: int, 
        page: int = 1, 
        page_size: int = 20,
        source_type: Optional[str] = None,
        search_query: Optional[str] = None,
        tags: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """获取用户记录列表"""
        try:
            # 构建查询条件
            filters = {"user_id": user_id}
            
            if source_type:
                filters["source_type"] = source_type
            
            # 执行查询
            records, total_count = self.record_repo.get_paginated(
                filters=filters,
                page=page,
                page_size=page_size,
                search_query=search_query,
                tags=tags
            )
            
            # 格式化响应
            formatted_records = [self._format_record_response(record) for record in records]
            
            return {
                "records": formatted_records,
                "pagination": {
                    "page": page,
                    "page_size": page_size,
                    "total_count": total_count,
                    "total_pages": (total_count + page_size - 1) // page_size
                }
            }
            
        except Exception as e:
            logger.error(f"获取用户记录列表失败: {str(e)}")
            raise
    
    def update_record(
        self, 
        record_id: int, 
        user_id: int, 
        updates: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """更新记录"""
        try:
            # 检查记录是否存在且属于用户
            record = self.record_repo.get_by_id_and_user(record_id, user_id)
            
            if not record:
                return None
            
            # 过滤允许更新的字段
            allowed_fields = ["content", "summary", "tags", "record_metadata"]
            filtered_updates = {k: v for k, v in updates.items() if k in allowed_fields}
            
            if not filtered_updates:
                raise ValueError("没有有效的更新字段")
            
            # 更新记录
            updated_record = self.record_repo.update(record_id, filtered_updates)
            
            # 如果内容发生变化，重新处理嵌入向量
            if "content" in filtered_updates:
                self._process_embedding_async(record_id)
            
            logger.info(f"记录更新成功: ID={record_id}")
            
            return self._format_record_response(updated_record)
            
        except Exception as e:
            logger.error(f"更新记录失败: {str(e)}")
            raise
    
    def delete_record(self, record_id: int, user_id: int) -> bool:
        """删除记录"""
        try:
            # 检查记录是否存在且属于用户
            record = self.record_repo.get_by_id_and_user(record_id, user_id)
            
            if not record:
                return False
            
            # 删除记录
            success = self.record_repo.delete(record_id)
            
            if success:
                logger.info(f"记录删除成功: ID={record_id}")
                
                # 这里可以添加删除向量数据库中的嵌入向量的逻辑
                # 由于LanceDB删除操作较复杂，暂时标记处理
                logger.info(f"记录 {record_id} 的嵌入向量需要清理")
            
            return success
            
        except Exception as e:
            logger.error(f"删除记录失败: {str(e)}")
            raise
    
    def batch_create_records(
        self, 
        user_id: int, 
        records_data: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """批量创建记录"""
        try:
            results = {
                "total": len(records_data),
                "success": 0,
                "failed": 0,
                "errors": [],
                "created_records": []
            }
            
            for record_data in records_data:
                try:
                    # 验证必要字段
                    if "source_type" not in record_data or "content" not in record_data:
                        raise ValueError("缺少必要字段: source_type 或 content")
                    
                    # 创建记录
                    record = self.create_record(
                        user_id=user_id,
                        source_type=record_data["source_type"],
                        content=record_data["content"],
                        summary=record_data.get("summary"),
                        tags=record_data.get("tags", []),
                        metadata=record_data.get("metadata", {})
                    )
                    
                    results["success"] += 1
                    results["created_records"].append(record)
                    
                except Exception as e:
                    results["failed"] += 1
                    results["errors"].append({
                        "record_data": record_data,
                        "error": str(e)
                    })
                    logger.error(f"批量创建记录失败: {str(e)}")
            
            logger.info(f"批量创建记录完成: 成功 {results['success']} 个，失败 {results['failed']} 个")
            
            return results
            
        except Exception as e:
            logger.error(f"批量创建记录失败: {str(e)}")
            raise
    
    def search_records(
        self, 
        user_id: int, 
        query: str, 
        page: int = 1, 
        page_size: int = 20,
        source_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """搜索记录"""
        try:
            # 使用向量搜索获取相似记录
            vector_results = self.embedding_service.search_similar_records(
                user_id=user_id,
                query=query,
                top_k=page_size,
                filters={"source_type": source_type} if source_type else None
            )
            
            # 格式化搜索结果
            search_results = []
            for result in vector_results:
                search_results.append({
                    "record": result["record"],
                    "similarity": result["similarity"],
                    "search_type": "vector"
                })
            
            # 如果向量搜索结果不足，补充文本搜索
            if len(search_results) < page_size:
                text_records, total_count = self.record_repo.get_paginated(
                    filters={"user_id": user_id},
                    page=page,
                    page_size=page_size - len(search_results),
                    search_query=query,
                    source_type=source_type
                )
                
                for record in text_records:
                    # 避免重复
                    if not any(r["record"]["id"] == record.id for r in search_results):
                        search_results.append({
                            "record": self._format_record_response(record),
                            "similarity": 0.5,  # 文本搜索的默认相似度
                            "search_type": "text"
                        })
            
            # 按相似度排序
            search_results.sort(key=lambda x: x["similarity"], reverse=True)
            
            return {
                "query": query,
                "results": search_results,
                "pagination": {
                    "page": page,
                    "page_size": page_size,
                    "total_count": len(search_results),
                    "total_pages": 1  # 搜索结果的页数计算较复杂，简化处理
                }
            }
            
        except Exception as e:
            logger.error(f"搜索记录失败: {str(e)}")
            raise
    
    def get_record_statistics(self, user_id: int) -> Dict[str, Any]:
        """获取记录统计信息"""
        try:
            # 获取用户所有记录
            user_records = self.record_repo.get_by_user(user_id, limit=100000)
            
            # 计算基本统计
            total_records = len(user_records)
            
            # 按来源类型统计
            source_stats = {}
            for record in user_records:
                source_type = record.source_type
                source_stats[source_type] = source_stats.get(source_type, 0) + 1
            
            # 按时间统计
            from datetime import datetime, timedelta
            
            today = datetime.utcnow().date()
            week_ago = today - timedelta(days=7)
            month_ago = today - timedelta(days=30)
            
            recent_7_days = sum(1 for r in user_records if r.created_at.date() >= week_ago)
            recent_30_days = sum(1 for r in user_records if r.created_at.date() >= month_ago)
            
            # 嵌入向量处理统计
            processed_count = sum(1 for r in user_records if r.embedding_id)
            unprocessed_count = total_records - processed_count
            
            return {
                "total_records": total_records,
                "source_distribution": source_stats,
                "recent_activity": {
                    "last_7_days": recent_7_days,
                    "last_30_days": recent_30_days
                },
                "embedding_status": {
                    "processed": processed_count,
                    "unprocessed": unprocessed_count,
                    "processing_rate": round(processed_count / total_records * 100, 2) if total_records > 0 else 0
                },
                "tags_summary": self._get_tags_summary(user_records)
            }
            
        except Exception as e:
            logger.error(f"获取记录统计失败: {str(e)}")
            raise
    
    def _get_tags_summary(self, records: List) -> Dict[str, Any]:
        """获取标签统计摘要"""
        try:
            tag_counts = {}
            for record in records:
                for tag in record.tags:
                    tag_counts[tag] = tag_counts.get(tag, 0) + 1
            
            # 按使用频率排序
            sorted_tags = sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)
            
            return {
                "total_unique_tags": len(tag_counts),
                "top_tags": sorted_tags[:10],  # 前10个最常用标签
                "tag_usage_distribution": tag_counts
            }
            
        except Exception as e:
            logger.error(f"获取标签统计失败: {str(e)}")
            return {"error": str(e)}
    
    def _format_record_response(self, record) -> Dict[str, Any]:
        """格式化记录响应"""
        return {
            "id": record.id,
            "user_id": record.user_id,
            "title": record.summary or "未命名记录",  # 使用summary作为title
            "sourceType": record.source_type,
            "content": record.content,
            "summary": record.summary,
            "tags": record.tags,
            "record_metadata": record.record_metadata,
            "embedding_id": record.embedding_id,
            "createdAt": record.created_at.isoformat(),
            "updatedAt": record.updated_at.isoformat() if record.updated_at else None
        }