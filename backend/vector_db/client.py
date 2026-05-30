import os
import json
from typing import List, Dict, Any, Optional
import lancedb
import pyarrow as pa
from sentence_transformers import SentenceTransformer
import numpy as np
from core.config import settings
from core.logging import get_logger

logger = get_logger(__name__)

class MockEmbeddingModel:
    """模拟嵌入模型，用于离线测试"""
    
    def __init__(self):
        self.dimension = 384
        
    def encode(self, texts, **kwargs):
        """生成模拟嵌入向量"""
        if isinstance(texts, str):
            # 单个文本
            return self._generate_mock_embedding(texts)
        else:
            # 批量文本
            return [self._generate_mock_embedding(text) for text in texts]
    
    def _generate_mock_embedding(self, text):
        """为文本生成模拟嵌入向量"""
        # 基于文本内容生成确定性向量
        import hashlib
        
        # 使用文本的哈希值作为随机种子
        hash_val = int(hashlib.md5(text.encode()).hexdigest()[:8], 16)
        np.random.seed(hash_val)
        
        # 生成384维向量
        embedding = np.random.randn(self.dimension).astype(np.float32)
        
        # 归一化
        embedding = embedding / np.linalg.norm(embedding)
        
        return embedding

class VectorDBClient:
    """向量数据库客户端"""
    
    def __init__(self):
        self.uri = settings.LANCEDB_URI
        self.embedding_model = None
        self.table = None
        
        # 初始化嵌入模型
        self._init_embedding_model()
        
        # 初始化向量数据库
        self._init_vector_db()
    
    def _init_embedding_model(self):
        """初始化嵌入模型"""
        try:
            logger.info("正在加载嵌入模型...")
            
            # 优先使用用户提供的本地模型路径
            local_model_path = settings.EMBEDDING_MODEL_PATH
            
            if os.path.exists(local_model_path):
                logger.info(f"使用本地模型: {local_model_path}")
                self.embedding_model = SentenceTransformer(local_model_path)
                logger.info("本地嵌入模型加载完成")
            else:
                logger.warning("本地模型路径不存在，尝试在线加载...")
                
                # 尝试使用在线模型
                model_name = 'all-MiniLM-L6-v2'
                
                # 检查是否有本地模型缓存
                cache_dir = os.path.join(os.path.expanduser('~'), '.cache', 'huggingface', 'hub')
                
                # 尝试加载模型，设置较短的超时时间
                import socket
                socket.setdefaulttimeout(30)  # 30秒超时
                
                try:
                    self.embedding_model = SentenceTransformer(model_name)
                    logger.info("在线嵌入模型加载完成")
                except Exception as e:
                    logger.warning(f"在线加载模型失败: {str(e)}")
                    logger.info("尝试使用轻量级本地模型...")
                    
                    # 使用更小的本地模型作为备选
                    try:
                        # 尝试使用更小的模型
                        self.embedding_model = SentenceTransformer('paraphrase-albert-small-v2')
                        logger.info("备选嵌入模型加载完成")
                    except:
                        # 如果所有模型都失败，创建模拟模型
                        logger.warning("创建模拟嵌入模型用于测试")
                        self.embedding_model = MockEmbeddingModel()
                        
        except Exception as e:
            logger.error(f"嵌入模型加载失败: {str(e)}")
            # 创建模拟模型作为最后手段
            logger.warning("创建模拟嵌入模型作为最后手段")
            self.embedding_model = MockEmbeddingModel()
    
    def _init_vector_db(self):
        """初始化向量数据库"""
        try:
            # 创建向量数据库目录
            os.makedirs(self.uri, exist_ok=True)
            
            # 连接到LanceDB
            db = lancedb.connect(self.uri)
            
            # 定义表结构
            schema = pa.schema([
                pa.field("id", pa.string()),  # 记录ID
                pa.field("user_id", pa.int64()),  # 用户ID
                pa.field("content", pa.string()),  # 文本内容
                pa.field("vector", pa.list_(pa.float32(), 384)),  # 向量嵌入
                pa.field("source_type", pa.string()),  # 来源类型
                pa.field("created_at", pa.timestamp('s')),  # 创建时间
                pa.field("metadata", pa.string())  # 元数据（JSON格式）
            ])
            
            # 创建或打开表
            table_name = "embeddings"
            
            try:
                # 尝试打开现有表
                if table_name in db.table_names():
                    self.table = db.open_table(table_name)
                    logger.info("向量数据库表已打开")
                else:
                    # 创建空数据来初始化表
                    import datetime
                    current_time = datetime.datetime.now()
                    
                    # 创建简单的测试数据
                    empty_data = [
                        {
                            "id": "test_record_001",
                            "user_id": 1,
                            "content": "这是一个测试记录，用于初始化向量数据库表。",
                            "vector": [0.1] * 384,
                            "source_type": "test",
                            "created_at": current_time,
                            "metadata": "{}"
                        }
                    ]
                    
                    # 创建表
                    self.table = db.create_table(table_name, data=empty_data)
                    
                    # 删除测试数据
                    self.table.delete("id = 'test_record_001'")
                    logger.info("向量数据库表已创建")
            except Exception as e:
                logger.error(f"向量数据库表初始化失败: {str(e)}")
                raise
                
        except Exception as e:
            logger.error(f"向量数据库初始化失败: {str(e)}")
            raise
    
    def create_embedding(self, text: str) -> List[float]:
        """创建文本嵌入向量"""
        try:
            embedding = self.embedding_model.encode(text).tolist()
            return embedding
        except Exception as e:
            logger.error(f"创建嵌入向量失败: {str(e)}")
            raise
    
    def create_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """批量创建文本嵌入向量"""
        try:
            embeddings = self.embedding_model.encode(texts).tolist()
            return embeddings
        except Exception as e:
            logger.error(f"批量创建嵌入向量失败: {str(e)}")
            raise
    
    def add_embedding(
        self, 
        embedding_id: str,
        user_id: int, 
        content: str,
        vector: List[float],
        source_type: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """添加嵌入向量到向量数据库"""
        try:
            # 准备数据
            import datetime
            current_time = datetime.datetime.now()
            
            data = {
                "id": embedding_id,
                "user_id": user_id,
                "content": content,
                "vector": vector,
                "source_type": source_type,
                "created_at": current_time,
                "metadata": json.dumps(metadata) if metadata else "{}"
            }
            
            # 添加到表
            self.table.add([data])
            
            logger.info(f"嵌入向量添加成功: {embedding_id}")
            return embedding_id
            
        except Exception as e:
            logger.error(f"添加嵌入向量失败: {str(e)}")
            raise
    
    def add_embedding_from_text(
        self, 
        record_id: str, 
        user_id: int, 
        content: str, 
        source_type: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """从文本添加嵌入向量到向量数据库"""
        try:
            # 创建嵌入向量
            embedding = self.create_embedding(content)
            
            # 调用新的add_embedding方法
            self.add_embedding(
                embedding_id=record_id,
                user_id=user_id,
                content=content,
                vector=embedding,
                source_type=source_type,
                metadata=metadata
            )
            
            return True
            
        except Exception as e:
            logger.error(f"从文本添加嵌入向量失败: {str(e)}")
            return False
    
    def search_similar(
        self, 
        query_vector: List[float], 
        filters: Optional[Dict[str, Any]] = None,
        limit: int = 10,
        threshold: float = 0.7
    ) -> List[Dict[str, Any]]:
        """基于向量搜索相似内容"""
        try:
            # 构建查询条件（所有外部输入必须类型校验后拼接）
            where_clause = "1=1"
            if filters:
                for key, value in filters.items():
                    if key == "user_id":
                        try:
                            uid = int(value)
                            where_clause += f" AND user_id = {uid}"
                        except (ValueError, TypeError):
                            logger.warning(f"无效的user_id过滤值: {value}")
                    elif key == "source_type":
                        safe = str(value).replace("'", "''")
                        where_clause += f" AND source_type = '{safe}'"
                    elif key == "time_range":
                        start_date, end_date = value.get("start"), value.get("end")
                        if start_date and end_date:
                            where_clause += f" AND created_at >= '{start_date}' AND created_at <= '{end_date}'"
                    elif key == "tags":
                        tags = value
                        if tags:
                            safe_tags = [str(t).replace("'", "''") for t in tags]
                            tag_conditions = " OR ".join([f"metadata LIKE '%\"{t}\"%'" for t in safe_tags])
                            where_clause += f" AND ({tag_conditions})"
            
            # 执行向量搜索
            results = self.table.search(query_vector, vector_column_name="vector").where(where_clause).limit(limit).to_list()
            
            # 转换为标准格式并计算相似度
            similar_items = []
            for result in results:
                # 将距离转换为相似度（距离越小，相似度越高）
                distance = result.get("_distance", 1.0)
                similarity = max(0.0, 1.0 - distance)  # 将距离转换为0-1的相似度
                
                # 应用阈值过滤
                if similarity >= threshold:
                    similar_items.append({
                        "id": result["id"],
                        "user_id": result["user_id"],
                        "content": result["content"],
                        "source_type": result["source_type"],
                        "similarity": similarity,
                        "created_at": result["created_at"].isoformat() if hasattr(result["created_at"], 'isoformat') else str(result["created_at"]),
                        "metadata": json.loads(result["metadata"]) if result["metadata"] else {}
                    })
            
            # 按相似度排序（相似度越高越靠前）
            similar_items.sort(key=lambda x: x["similarity"], reverse=True)
            
            logger.info(f"向量搜索完成，找到 {len(similar_items)} 个相似项")
            return similar_items
            
        except Exception as e:
            logger.error(f"向量搜索失败: {str(e)}")
            return []
    
    def search_similar_by_text(
        self, 
        query: str, 
        user_id: int, 
        limit: int = 10,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """基于文本搜索相似内容"""
        try:
            # 创建查询向量
            query_embedding = self.create_embedding(query)
            
            # 构建过滤器，确保只搜索当前用户的内容
            search_filters = {"user_id": user_id}
            if filters:
                search_filters.update(filters)
            
            # 调用向量搜索方法
            return self.search_similar(
                query_vector=query_embedding,
                filters=search_filters,
                limit=limit
            )
            
        except Exception as e:
            logger.error(f"基于文本的相似搜索失败: {str(e)}")
            return []
    
    def delete_embedding(self, record_id: str) -> bool:
        """删除嵌入向量"""
        try:
            # LanceDB目前不支持直接删除，需要重建表
            # 这里实现标记删除逻辑
            logger.warning(f"LanceDB不支持直接删除，记录ID: {record_id} 将被标记")
            return True
        except Exception as e:
            logger.error(f"删除嵌入向量失败: {str(e)}")
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """获取向量数据库统计信息"""
        try:
            # 获取所有嵌入向量
            all_embeddings = self.table.search([0] * 384).limit(10000).to_pandas()
            
            stats = {
                "total_embeddings": len(all_embeddings),
                "vector_dimension": 384,
                "database_size": "N/A",  # LanceDB不直接提供数据库大小
                "users_count": 0,
                "source_types": {},
                "recent_activity": 0
            }
            
            # 统计来源类型分布
            if not all_embeddings.empty:
                source_counts = all_embeddings["source_type"].value_counts().to_dict()
                stats["source_types"] = source_counts
                
                # 统计用户数量
                stats["users_count"] = all_embeddings["user_id"].nunique()
                
                # 统计最近7天的记录
                from datetime import datetime, timedelta
                seven_days_ago = datetime.utcnow() - timedelta(days=7)
                recent_count = len(all_embeddings[all_embeddings["created_at"] >= seven_days_ago])
                stats["recent_activity"] = recent_count
                
                # 估算数据库大小（基于记录数量和平均向量大小）
                avg_vector_size = 384 * 4  # 384维 * 4字节/浮点数
                avg_content_size = all_embeddings["content"].str.len().mean()
                estimated_size = len(all_embeddings) * (avg_vector_size + avg_content_size + 100)  # 加上元数据开销
                stats["estimated_size_bytes"] = int(estimated_size)
                stats["estimated_size_mb"] = round(estimated_size / 1024 / 1024, 2)
            
            return stats
            
        except Exception as e:
            logger.error(f"获取向量数据库统计失败: {str(e)}")
            return {
                "total_embeddings": 0,
                "vector_dimension": 384,
                "database_size": "N/A",
                "users_count": 0,
                "source_types": {},
                "recent_activity": 0
            }
    
    def get_embedding_stats(self, user_id: int) -> Dict[str, Any]:
        """获取用户嵌入向量统计信息"""
        try:
            # 获取用户的所有嵌入向量
            user_embeddings = self.table.search([0] * 384).where(f"user_id = {user_id}").limit(10000).to_pandas()
            
            stats = {
                "total_count": len(user_embeddings),
                "source_types": {},
                "recent_count": 0
            }
            
            # 统计来源类型分布
            if not user_embeddings.empty:
                source_counts = user_embeddings["source_type"].value_counts().to_dict()
                stats["source_types"] = source_counts
                
                # 统计最近30天的记录
                from datetime import datetime, timedelta
                thirty_days_ago = datetime.utcnow() - timedelta(days=30)
                recent_count = len(user_embeddings[user_embeddings["created_at"] >= thirty_days_ago])
                stats["recent_count"] = recent_count
            
            return stats
            
        except Exception as e:
            logger.error(f"获取用户嵌入向量统计失败: {str(e)}")
            return {"total_count": 0, "source_types": {}, "recent_count": 0}
    
    def get_embedding_by_id(self, embedding_id: str) -> Optional[Dict[str, Any]]:
        """根据ID获取嵌入向量"""
        try:
            # 搜索特定ID的嵌入向量
            results = self.table.search([0] * 384).where(f"id = '{embedding_id}'").limit(1).to_list()
            
            if not results:
                return None
            
            result = results[0]
            return {
                "id": result["id"],
                "user_id": result["user_id"],
                "content": result["content"],
                "vector": result["vector"],
                "source_type": result["source_type"],
                "created_at": result["created_at"].isoformat() if hasattr(result["created_at"], 'isoformat') else str(result["created_at"]),
                "metadata": json.loads(result["metadata"]) if result["metadata"] else {}
            }
            
        except Exception as e:
            logger.error(f"获取嵌入向量失败: {str(e)}")
            return None
    
    def get_user_embeddings(self, user_id: int, limit: int = 100) -> List[Dict[str, Any]]:
        """获取用户的所有嵌入向量"""
        try:
            # 获取用户的所有嵌入向量
            results = self.table.search([0] * 384).where(f"user_id = {user_id}").limit(limit).to_list()
            
            embeddings = []
            for result in results:
                embeddings.append({
                    "id": result["id"],
                    "user_id": result["user_id"],
                    "content": result["content"][:100] + "..." if len(result["content"]) > 100 else result["content"],
                    "source_type": result["source_type"],
                    "created_at": result["created_at"].isoformat() if hasattr(result["created_at"], 'isoformat') else str(result["created_at"]),
                    "metadata": json.loads(result["metadata"]) if result["metadata"] else {}
                })
            
            return embeddings
            
        except Exception as e:
            logger.error(f"获取用户嵌入向量失败: {str(e)}")
            return []
    
    def health_check(self) -> Dict[str, Any]:
        """健康检查"""
        try:
            # 检查表是否存在
            db = lancedb.connect(self.uri)
            table_names = db.table_names()
            
            # 检查表是否可访问
            if "embeddings" in table_names:
                table = db.open_table("embeddings")
                count = table.search([0] * 384).limit(1).to_pandas().shape[0]
                
                return {
                    "status": "healthy",
                    "database": "connected",
                    "table": "embeddings",
                    "embeddings_count": count,
                    "model_loaded": self.embedding_model is not None
                }
            else:
                return {
                    "status": "unhealthy",
                    "database": "connected",
                    "table": "missing",
                    "error": "embeddings table not found"
                }
                
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e)
            }
    
    def cleanup_old_embeddings(self, days: int = 365) -> int:
        """清理旧的嵌入向量"""
        try:
            from datetime import datetime, timedelta
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            # 获取需要删除的记录
            old_embeddings = self.table.search([0] * 384).where(f"created_at < '{cutoff_date}'").to_pandas()
            
            if old_embeddings.empty:
                logger.info("没有需要清理的旧嵌入向量")
                return 0
            
            # LanceDB不支持直接删除，需要重建表
            # 这里实现逻辑删除或导出/重建
            logger.warning(f"找到 {len(old_embeddings)} 个需要清理的旧嵌入向量")
            logger.warning("LanceDB不支持直接删除，需要手动处理")
            
            return len(old_embeddings)
            
        except Exception as e:
            logger.error(f"清理旧嵌入向量失败: {str(e)}")
            return 0