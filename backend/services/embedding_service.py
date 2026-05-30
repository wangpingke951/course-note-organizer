import logging
import os
from typing import List, Dict, Any, Optional, Tuple
from sqlalchemy.orm import Session
import numpy as np
from database.models import Record
from repositories.record_repository import RecordRepository
from vector_db.client import VectorDBClient
from core.exceptions import ProcessingException, ValidationException
from core.config import settings

logger = logging.getLogger(__name__)

class EmbeddingService:
    """嵌入和检索服务类"""
    
    def __init__(self, db: Session):
        self.db = db
        self.record_repo = RecordRepository(db)
        self.vector_db = VectorDBClient()
        self.embedding_model = self._load_embedding_model()
    
    def process_record_embedding(self, record_id: int) -> Dict[str, Any]:
        """处理记录的嵌入向量生成"""
        try:
            logger.info(f"开始处理记录嵌入向量，记录ID: {record_id}")
            
            # 获取记录
            record = self.record_repo.get_by_id(record_id)
            if not record:
                raise ValidationException(f"记录不存在: ID={record_id}")
            
            # 如果记录已经有嵌入向量，跳过处理
            if record.embedding_id:
                logger.info(f"记录已有嵌入向量，跳过处理: ID={record_id}")
                return {
                    "record_id": record_id,
                    "status": "skipped",
                    "embedding_id": record.embedding_id
                }
            
            # 生成嵌入向量
            embedding_vector = self._generate_embedding(record.content)
            
            # 存储到向量数据库
            embedding_id = self._store_embedding(
                embedding_id=f"embedding_{record.id}",
                user_id=record.user_id,
                content=record.content,
                embedding=embedding_vector,
                source_type=record.source_type,
                metadata=record.record_metadata
            )
            
            # 更新记录的嵌入ID
            self.record_repo.update_embedding_id(record_id, embedding_id)
            
            logger.info(f"记录嵌入向量处理完成: ID={record_id}, 嵌入ID={embedding_id}")
            
            return {
                "record_id": record_id,
                "status": "completed",
                "embedding_id": embedding_id,
                "vector_dimension": len(embedding_vector)
            }
            
        except Exception as e:
            logger.error(f"处理记录嵌入向量失败: {str(e)}")
            raise ProcessingException(f"嵌入向量处理失败: {str(e)}")
    
    def search_similar_records(
        self, 
        query: str, 
        user_id: int, 
        limit: int = 10,
        threshold: float = 0.7,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """搜索相似的记录"""
        try:
            logger.info(f"开始相似性搜索，用户ID: {user_id}, 查询: {query}")
            
            # 生成查询向量的嵌入
            query_embedding = self._generate_embedding(query)
            
            # 构建搜索过滤器
            search_filters = {"user_id": user_id}
            if filters:
                search_filters.update(filters)
            
            # 在向量数据库中搜索
            similar_results = self.vector_db.search_similar(
                query_vector=query_embedding,
                filters=search_filters,
                limit=limit,
                threshold=threshold
            )
            
            # 格式化结果
            formatted_results = []
            for result in similar_results:
                record_info = {
                    "record": {
                        "id": result["id"],
                        "user_id": result["user_id"],
                        "content": result["content"],
                        "source_type": result["source_type"],
                        "created_at": result["created_at"]
                    },
                    "similarity": result["similarity"],
                    "search_type": "vector"
                }
                formatted_results.append(record_info)
            
            logger.info(f"相似性搜索完成，找到 {len(formatted_results)} 个结果")
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"相似性搜索失败: {str(e)}")
            raise ProcessingException(f"相似性搜索失败: {str(e)}")
    
    def search_hybrid(
        self,
        query: str,
        user_id: int,
        vector_limit: int = 5,
        text_limit: int = 5,
        threshold: float = 0.7
    ) -> Dict[str, Any]:
        """混合搜索（向量搜索 + 文本搜索）"""
        try:
            logger.info(f"开始混合搜索，用户ID: {user_id}, 查询: {query}")
            
            # 向量搜索
            vector_results = self.search_similar_records(
                query=query,
                user_id=user_id,
                limit=vector_limit,
                threshold=threshold
            )
            
            # 文本搜索
            text_results = self._text_search(query, user_id, text_limit)
            
            # 合并和去重结果
            combined_results = self._merge_search_results(vector_results, text_results)
            
            # 按相似度排序
            combined_results.sort(key=lambda x: x["similarity"], reverse=True)
            
            logger.info(f"混合搜索完成，向量结果: {len(vector_results)}, 文本结果: {len(text_results)}")
            
            return {
                "query": query,
                "vector_results_count": len(vector_results),
                "text_results_count": len(text_results),
                "combined_results": combined_results[:vector_limit + text_limit],
                "search_type": "hybrid"
            }
            
        except Exception as e:
            logger.error(f"混合搜索失败: {str(e)}")
            raise ProcessingException(f"混合搜索失败: {str(e)}")
    
    def get_context_for_rag(
        self,
        query: str,
        user_id: int,
        record_ids: Optional[List[int]] = None,
        time_range: Optional[Dict[str, Any]] = None,
        tags: Optional[List[str]] = None,
        context_limit: int = 5
    ) -> Dict[str, Any]:
        """为RAG获取上下文信息"""
        try:
            logger.info(f"为RAG获取上下文，用户ID: {user_id}, 查询: {query}")
            
            # 构建搜索过滤器
            filters = {}
            
            # 时间范围过滤
            if time_range:
                filters["time_range"] = time_range
            
            # 标签过滤
            if tags:
                filters["tags"] = tags
            
            # 如果提供了特定记录ID，优先使用
            if record_ids:
                # 获取指定记录的上下文
                context_records = self._get_records_by_ids(record_ids, user_id)
                
                # 基于这些记录进行扩展搜索
                if context_records:
                    # 使用第一个记录的内容作为扩展查询
                    base_query = context_records[0]["content"]
                    extended_query = f"{query} {base_query}"
                    
                    # 搜索相似记录
                    similar_results = self.search_similar_records(
                        query=extended_query,
                        user_id=user_id,
                        limit=context_limit,
                        threshold=0.5  # 降低阈值以获取更多相关结果
                    )
                    
                    # 合并结果
                    all_records = context_records + [r["record"] for r in similar_results]
                else:
                    all_records = []
            else:
                # 直接基于查询进行搜索
                search_results = self.search_hybrid(
                    query=query,
                    user_id=user_id,
                    vector_limit=context_limit,
                    text_limit=context_limit
                )
                all_records = [r["record"] for r in search_results["combined_results"]]
            
            # 去重
            unique_records = self._deduplicate_records(all_records)
            
            # 构建上下文
            context_text = self._build_context_text(unique_records[:context_limit])
            
            logger.info(f"RAG上下文构建完成，记录数量: {len(unique_records)}")
            
            return {
                "query": query,
                "context_records": unique_records[:context_limit],
                "context_text": context_text,
                "total_records": len(unique_records),
                "used_records": min(len(unique_records), context_limit)
            }
            
        except Exception as e:
            logger.error(f"RAG上下文获取失败: {str(e)}")
            raise ProcessingException(f"RAG上下文获取失败: {str(e)}")
    
    def batch_process_embeddings(self, record_ids: List[int]) -> Dict[str, Any]:
        """批量处理记录嵌入向量"""
        try:
            logger.info(f"开始批量处理嵌入向量，记录数量: {len(record_ids)}")
            
            results = {
                "total": len(record_ids),
                "completed": 0,
                "failed": 0,
                "skipped": 0,
                "details": []
            }
            
            for record_id in record_ids:
                try:
                    result = self.process_record_embedding(record_id)
                    results["details"].append(result)
                    
                    if result["status"] == "completed":
                        results["completed"] += 1
                    elif result["status"] == "skipped":
                        results["skipped"] += 1
                        
                except Exception as e:
                    logger.error(f"处理记录嵌入向量失败: {record_id}, 错误: {str(e)}")
                    results["failed"] += 1
                    results["details"].append({
                        "record_id": record_id,
                        "status": "failed",
                        "error": str(e)
                    })
            
            logger.info(f"批量处理完成: 成功{results['completed']}, 跳过{results['skipped']}, 失败{results['failed']}")
            
            return results
            
        except Exception as e:
            logger.error(f"批量处理嵌入向量失败: {str(e)}")
            raise ProcessingException(f"批量处理失败: {str(e)}")
    
    def get_embedding_stats(self, user_id: int) -> Dict[str, Any]:
        """获取嵌入向量统计信息"""
        try:
            # 获取用户的记录统计
            records = self.record_repo.get_by_user(user_id, limit=1000)
            
            total_records = len(records)
            processed_count = sum(1 for r in records if r.embedding_id)
            unprocessed_count = total_records - processed_count
            
            # 获取向量数据库统计
            vector_stats = self.vector_db.get_stats()
            
            return {
                "user_id": user_id,
                "total_records": total_records,
                "processed_records": processed_count,
                "unprocessed_records": unprocessed_count,
                "processing_rate": processed_count / total_records if total_records > 0 else 0,
                "vector_database": vector_stats
            }
            
        except Exception as e:
            logger.error(f"获取嵌入统计失败: {str(e)}")
            raise ProcessingException(f"统计获取失败: {str(e)}")
    
    def _load_embedding_model(self):
        """加载嵌入模型"""
        try:
            model_path = settings.EMBEDDING_MODEL_PATH
            if model_path and os.path.exists(model_path):
                logger.info(f"正在从本地路径加载嵌入模型: {model_path}")
                from sentence_transformers import SentenceTransformer
                model = SentenceTransformer(model_path)
                logger.info("本地嵌入模型加载成功")
                return model

            logger.warning(f"模型路径不存在或未配置: {model_path}，回退到模拟模型")
            return self._create_mock_model()

        except Exception as e:
            logger.error(f"加载嵌入模型失败: {str(e)}")
            logger.warning("回退到模拟嵌入模型以保持功能")
            return self._create_mock_model()

    def _create_mock_model(self):
        """创建模拟嵌入模型作为备用"""
        class MockEmbeddingModel:
            def encode(self, texts):
                if isinstance(texts, str):
                    texts = [texts]
                embeddings = []
                for text in texts:
                    import hashlib
                    hash_val = int(hashlib.md5(text.encode()).hexdigest(), 16)
                    np.random.seed(hash_val % (2**32))
                    embedding = np.random.randn(384).astype(np.float32)
                    embedding = embedding / np.linalg.norm(embedding)
                    embeddings.append(embedding)
                return embeddings if len(embeddings) > 1 else embeddings[0]
        return MockEmbeddingModel()
    
    def _generate_embedding(self, text: str) -> List[float]:
        """生成文本嵌入向量"""
        try:
            if not text or len(text.strip()) == 0:
                raise ValidationException("文本内容不能为空")
            
            # 使用模型生成嵌入向量
            embedding = self.embedding_model.encode(text)
            
            # 转换为Python列表
            if hasattr(embedding, 'tolist'):
                embedding = embedding.tolist()
            
            return embedding
            
        except Exception as e:
            logger.error(f"生成嵌入向量失败: {str(e)}")
            raise ProcessingException(f"向量生成失败: {str(e)}")
    
    def _store_embedding(
        self,
        embedding_id: str,
        user_id: int,
        content: str,
        embedding: List[float],
        source_type: str,
        metadata: Dict[str, Any]
    ) -> str:
        """存储嵌入向量到向量数据库"""
        try:
            # 存储到向量数据库
            self.vector_db.add_embedding(
                embedding_id=embedding_id,
                user_id=user_id,
                content=content,
                vector=embedding,
                source_type=source_type,
                metadata=metadata
            )
            
            return embedding_id
            
        except Exception as e:
            logger.error(f"存储嵌入向量失败: {str(e)}")
            raise ProcessingException(f"向量存储失败: {str(e)}")
    
    def _text_search(self, query: str, user_id: int, limit: int) -> List[Dict[str, Any]]:
        """文本搜索"""
        try:
            # 使用记录仓储的搜索功能
            records = self.record_repo.search_by_content(user_id, query, limit)
            
            results = []
            for record in records:
                # 计算简单的文本相似度（基于关键词匹配）
                similarity = self._calculate_text_similarity(query, record.content)
                
                results.append({
                    "record": {
                        "id": record.id,
                        "user_id": record.user_id,
                        "content": record.content,
                        "source_type": record.source_type,
                        "created_at": record.created_at.isoformat()
                    },
                    "similarity": similarity,
                    "search_type": "text"
                })
            
            return results
            
        except Exception as e:
            logger.error(f"文本搜索失败: {str(e)}")
            return []
    
    def _calculate_text_similarity(self, query: str, content: str) -> float:
        """计算文本相似度"""
        try:
            # 简单的关键词匹配相似度计算
            query_words = set(query.lower().split())
            content_words = set(content.lower().split())
            
            if not query_words or not content_words:
                return 0.0
            
            intersection = query_words.intersection(content_words)
            union = query_words.union(content_words)
            
            return len(intersection) / len(union) if union else 0.0
            
        except Exception as e:
            logger.error(f"计算文本相似度失败: {str(e)}")
            return 0.0
    
    def _merge_search_results(self, vector_results: List[Dict], text_results: List[Dict]) -> List[Dict]:
        """合并搜索结果"""
        # 使用字典来去重，基于记录ID
        merged_dict = {}
        
        # 添加向量搜索结果
        for result in vector_results:
            record_id = result["record"]["id"]
            merged_dict[record_id] = result
        
        # 添加文本搜索结果，如果记录已存在则比较相似度
        for result in text_results:
            record_id = result["record"]["id"]
            if record_id in merged_dict:
                # 如果向量搜索的相似度更高，保留向量搜索结果
                if result["similarity"] > merged_dict[record_id]["similarity"]:
                    merged_dict[record_id] = result
            else:
                merged_dict[record_id] = result
        
        return list(merged_dict.values())
    
    def _get_records_by_ids(self, record_ids: List[int], user_id: int) -> List[Dict[str, Any]]:
        """根据ID获取记录"""
        records = []
        for record_id in record_ids:
            record = self.record_repo.get_by_id_and_user(record_id, user_id)
            if record:
                records.append({
                    "id": record.id,
                    "user_id": record.user_id,
                    "content": record.content,
                    "source_type": record.source_type,
                    "created_at": record.created_at.isoformat()
                })
        return records
    
    def _deduplicate_records(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """去重记录"""
        seen_ids = set()
        unique_records = []
        
        for record in records:
            if record["id"] not in seen_ids:
                seen_ids.add(record["id"])
                unique_records.append(record)
        
        return unique_records
    
    def _build_context_text(self, records: List[Dict[str, Any]]) -> str:
        """构建上下文文本"""
        if not records:
            return ""
        
        context_parts = []
        for i, record in enumerate(records):
            # 限制每个记录的内容长度
            content = record["content"]
            if len(content) > 500:
                content = content[:500] + "..."
            
            context_parts.append(f"记录 {i+1} ({record['source_type']}): {content}")
        
        return "\n\n".join(context_parts)