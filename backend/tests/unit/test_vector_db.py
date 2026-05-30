import pytest
from unittest.mock import Mock, patch
from vector_db.client import VectorDBClient
from services.embedding_service import EmbeddingService

class TestVectorDBClient:
    """向量数据库客户端测试类"""
    
    @pytest.fixture
    def mock_vector_db(self):
        """模拟向量数据库客户端"""
        with patch('vector_db.client.SentenceTransformer') as mock_model, \
             patch('vector_db.client.lancedb') as mock_lancedb:

            # 模拟嵌入模型
            import numpy as np
            mock_model_instance = Mock()
            mock_model_instance.encode.return_value = np.array([0.1] * 384, dtype=np.float32)
            mock_model.return_value = mock_model_instance

            # 模拟LanceDB连接和表
            mock_db = Mock()
            mock_table = Mock()
            mock_table.schema = Mock()
            mock_db.table_names.return_value = []
            mock_db.create_table.return_value = mock_table
            mock_lancedb.connect.return_value = mock_db

            client = VectorDBClient()
            client.embedding_model = mock_model_instance
            client.table = mock_table

            yield client
    
    def test_create_embedding(self, mock_vector_db):
        """测试创建嵌入向量"""
        text = "测试文本内容"
        embedding = mock_vector_db.create_embedding(text)
        
        assert len(embedding) == 384
        assert all(isinstance(x, float) for x in embedding)
        mock_vector_db.embedding_model.encode.assert_called_once_with(text)
    
    def test_create_embeddings_batch(self, mock_vector_db):
        """测试批量创建嵌入向量"""
        import numpy as np
        texts = ["文本1", "文本2", "文本3"]
        mock_vector_db.embedding_model.encode.return_value = np.array([[0.1] * 384 for _ in texts], dtype=np.float32)
        embeddings = mock_vector_db.create_embeddings_batch(texts)

        assert len(embeddings) == 3
        assert all(len(emb) == 384 for emb in embeddings)
        mock_vector_db.embedding_model.encode.assert_called_once_with(texts)
    
    def test_add_embedding(self, mock_vector_db):
        """测试添加嵌入向量"""
        result = mock_vector_db.add_embedding(
            embedding_id="test_123",
            user_id=1,
            content="测试内容",
            vector=[0.0] * 384,
            source_type="screenshot"
        )

        assert result == "test_123"
        mock_vector_db.table.add.assert_called_once()
    
    def test_search_similar(self, mock_vector_db):
        """测试搜索相似内容"""
        # 模拟搜索结果
        mock_results = Mock()
        mock_results.to_list.return_value = []
        mock_vector_db.table.search.return_value.where.return_value.limit.return_value = mock_results

        results = mock_vector_db.search_similar(
            query_vector=[0.0] * 384,
            filters={"user_id": 1},
            limit=5
        )

        assert isinstance(results, list)
        mock_vector_db.table.search.assert_called_once()

class TestEmbeddingService:
    """嵌入服务测试类"""
    
    @pytest.fixture
    def mock_service(self, test_db):
        """模拟嵌入服务"""
        with patch('services.embedding_service.VectorDBClient') as mock_client:
            mock_vector_db = Mock()
            mock_client.return_value = mock_vector_db
            
            service = EmbeddingService(test_db)
            service.vector_db = mock_vector_db
            
            yield service
    
    def test_process_record_embedding_success(self, mock_service, test_db):
        """测试成功处理记录嵌入向量"""
        from database.models import User, Record
        
        # 创建测试用户和记录
        user = User(
            username="test_user",
            email="test@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        record = Record(
            user_id=user.id,
            source_type="screenshot",
            content="测试记录内容",
            summary="测试摘要"
        )
        test_db.add(record)
        test_db.commit()
        
        # 模拟向量数据库操作
        mock_service.vector_db.add_embedding.return_value = True
        
        result = mock_service.process_record_embedding(record.id)
        
        assert result["status"] == "completed"
        assert "embedding_id" in result
        mock_service.vector_db.add_embedding.assert_called_once()
    
    def test_process_record_embedding_already_processed(self, mock_service, test_db):
        """测试已处理过的记录"""
        from database.models import User, Record
        
        user = User(
            username="test_user2",
            email="test2@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        record = Record(
            user_id=user.id,
            source_type="url",
            content="已处理内容",
            embedding_id="existing_embedding_123"
        )
        test_db.add(record)
        test_db.commit()
        
        result = mock_service.process_record_embedding(record.id)
        
        assert result["status"] == "skipped"
        mock_service.vector_db.add_embedding.assert_not_called()
    
    def test_process_record_embedding_no_content(self, mock_service, test_db):
        """测试没有内容的记录"""
        from database.models import User, Record
        from core.exceptions import ProcessingException

        user = User(
            username="test_user3",
            email="test3@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()

        record = Record(
            user_id=user.id,
            source_type="file",
            content="",
            processed_content=None
        )
        test_db.add(record)
        test_db.commit()

        with pytest.raises(ProcessingException):
            mock_service.process_record_embedding(record.id)
    
    def test_search_similar_records(self, mock_service, test_db):
        """测试搜索相似记录"""
        from database.models import User, Record
        
        user = User(
            username="search_user",
            email="search@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 模拟向量搜索结果
        mock_service.vector_db.search_similar.return_value = [
            {
                "id": 1,
                "user_id": user.id,
                "content": "相似内容1",
                "source_type": "screenshot",
                "similarity": 0.85,
                "created_at": "2024-01-01T00:00:00",
                "metadata": "{}"
            }
        ]

        # 创建对应的记录
        record = Record(
            id=1,
            user_id=user.id,
            source_type="screenshot",
            content="相似内容1"
        )
        test_db.add(record)
        test_db.commit()

        results = mock_service.search_similar_records(
            user_id=user.id,
            query="测试查询",
            limit=5
        )

        assert len(results) == 1
        assert results[0]["record"]["id"] == 1
        assert results[0]["similarity"] == 0.85
    
    def test_get_context_for_organization(self, mock_service, test_db):
        """测试获取整理上下文"""
        from database.models import User, Record

        user = User(
            username="context_user",
            email="context@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()

        # 创建测试记录
        record1 = Record(
            user_id=user.id,
            source_type="screenshot",
            content="选中记录内容1"
        )
        record2 = Record(
            user_id=user.id,
            source_type="url",
            content="选中记录内容2"
        )
        test_db.add_all([record1, record2])
        test_db.commit()

        # 模拟搜索返回空结果
        mock_service.search_similar_records = Mock(return_value=[])

        result = mock_service.get_context_for_rag(
            user_id=user.id,
            query="选中记录内容1",
            record_ids=[record1.id, record2.id],
            context_limit=10
        )

        assert len(result["context_records"]) == 2
    
    def test_get_embedding_stats(self, mock_service, test_db):
        """测试获取嵌入向量统计"""
        from database.models import User, Record
        
        user = User(
            username="stats_user",
            email="stats@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 创建测试记录
        record1 = Record(
            user_id=user.id,
            source_type="screenshot",
            content="记录1",
            embedding_id="embedding_1"
        )
        record2 = Record(
            user_id=user.id,
            source_type="url",
            content="记录2"
            # 没有embedding_id，表示未处理
        )
        test_db.add_all([record1, record2])
        test_db.commit()
        
        # 模拟向量数据库统计
        mock_service.vector_db.get_embedding_stats.return_value = {
            "total_count": 1,
            "source_types": {"screenshot": 1},
            "recent_count": 1
        }
        
        stats = mock_service.get_embedding_stats(user_id=user.id)
        
        assert "vector_database" in stats
        assert "processed_records" in stats
        assert "processing_status" not in stats
        assert "unprocessed_records" in stats
        
        # 验证处理状态统计
        assert stats["total_records"] == 2
        assert stats["processed_records"] == 1
        assert stats["unprocessed_records"] == 1