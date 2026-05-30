import pytest
from unittest.mock import Mock, patch, MagicMock
from sqlalchemy.orm import Session
from services.embedding_service import EmbeddingService
from database.models import Record, User
from core.exceptions import ValidationException, ProcessingException

class TestEmbeddingService:
    
    @pytest.fixture
    def mock_db(self):
        """创建模拟数据库会话"""
        return Mock(spec=Session)
    
    @pytest.fixture
    def mock_service(self, mock_db):
        """创建模拟服务实例"""
        service = EmbeddingService(mock_db)
        
        # 模拟嵌入模型
        service.embedding_model = Mock()
        service.embedding_model.encode.return_value = [0.1] * 384
        
        # 模拟向量数据库
        service.vector_db = Mock()
        service.vector_db.add_embedding.return_value = "embedding_123"
        service.vector_db.search_similar.return_value = [
            {
                "id": 1,
                "user_id": 1,
                "content": "测试内容1",
                "source_type": "text",
                "created_at": "2024-01-01T00:00:00",
                "similarity": 0.85
            },
            {
                "id": 2,
                "user_id": 1,
                "content": "测试内容2",
                "source_type": "url",
                "created_at": "2024-01-02T00:00:00",
                "similarity": 0.75
            }
        ]
        service.vector_db.get_stats.return_value = {
            "total_embeddings": 100,
            "vector_dimension": 384,
            "database_size": "2.5MB"
        }
        
        # 模拟记录仓储
        service.record_repo = Mock()
        
        return service
    
    def test_process_record_embedding_success(self, mock_service, mock_db):
        """测试成功处理记录嵌入向量"""
        # 模拟记录
        mock_record = Mock()
        mock_record.id = 1
        mock_record.user_id = 1
        mock_record.content = "测试记录内容"
        mock_record.source_type = "text"
        mock_record.record_metadata = {}
        mock_record.embedding_id = None
        
        mock_service.record_repo.get_by_id.return_value = mock_record
        mock_service.record_repo.update_embedding_id.return_value = None
        
        # 执行测试
        result = mock_service.process_record_embedding(1)
        
        # 验证结果
        assert result["record_id"] == 1
        assert result["status"] == "completed"
        assert result["embedding_id"] == "embedding_1"
        assert result["vector_dimension"] == 384
        
        # 验证方法调用
        mock_service.record_repo.get_by_id.assert_called_once_with(1)
        mock_service.embedding_model.encode.assert_called_once_with("测试记录内容")
        mock_service.vector_db.add_embedding.assert_called_once()
        mock_service.record_repo.update_embedding_id.assert_called_once_with(1, "embedding_1")
    
    def test_process_record_embedding_record_not_found(self, mock_service):
        """测试处理不存在的记录"""
        mock_service.record_repo.get_by_id.return_value = None
        
        with pytest.raises(ProcessingException) as exc_info:
            mock_service.process_record_embedding(999)

        assert "嵌入向量处理失败" in str(exc_info.value)
    
    def test_process_record_embedding_already_processed(self, mock_service):
        """测试已处理的记录跳过处理"""
        mock_record = Mock()
        mock_record.id = 1
        mock_record.embedding_id = "existing_embedding"
        
        mock_service.record_repo.get_by_id.return_value = mock_record
        
        result = mock_service.process_record_embedding(1)
        
        assert result["status"] == "skipped"
        assert result["embedding_id"] == "existing_embedding"
        
        # 验证没有调用嵌入生成和存储方法
        mock_service.embedding_model.encode.assert_not_called()
        mock_service.vector_db.add_embedding.assert_not_called()
    
    def test_search_similar_records_success(self, mock_service):
        """测试成功搜索相似记录"""
        # 执行测试
        results = mock_service.search_similar_records(
            query="测试查询",
            user_id=1,
            limit=10,
            threshold=0.7
        )
        
        # 验证结果
        assert len(results) == 2
        assert results[0]["record"]["id"] == 1
        assert results[0]["similarity"] == 0.85
        assert results[0]["search_type"] == "vector"
        
        # 验证方法调用
        mock_service.embedding_model.encode.assert_called_once_with("测试查询")
        mock_service.vector_db.search_similar.assert_called_once()
    
    def test_search_hybrid_success(self, mock_service):
        """测试成功执行混合搜索"""
        # 模拟文本搜索结果
        mock_service._text_search = Mock(return_value=[
            {
                "record": {
                    "id": 3,
                    "user_id": 1,
                    "content": "文本搜索结果",
                    "source_type": "text",
                    "created_at": "2024-01-03T00:00:00"
                },
                "similarity": 0.6,
                "search_type": "text"
            }
        ])
        
        # 执行测试
        result = mock_service.search_hybrid(
            query="测试查询",
            user_id=1,
            vector_limit=5,
            text_limit=5
        )
        
        # 验证结果
        assert result["query"] == "测试查询"
        assert result["vector_results_count"] == 2
        assert result["text_results_count"] == 1
        assert len(result["combined_results"]) == 3
        assert result["search_type"] == "hybrid"
    
    def test_get_context_for_rag_with_record_ids(self, mock_service):
        """测试基于记录ID获取RAG上下文"""
        # 模拟记录获取
        mock_service._get_records_by_ids = Mock(return_value=[
            {
                "id": 1,
                "user_id": 1,
                "content": "指定记录内容",
                "source_type": "text",
                "created_at": "2024-01-01T00:00:00"
            }
        ])
        
        # 执行测试
        context = mock_service.get_context_for_rag(
            query="测试查询",
            user_id=1,
            record_ids=[1, 2],
            context_limit=5
        )
        
        # 验证结果
        assert context["query"] == "测试查询"
        assert len(context["context_records"]) == 2
        assert "指定记录内容" in context["context_text"]
        
        # 验证方法调用
        mock_service._get_records_by_ids.assert_called_once_with([1, 2], 1)
    
    def test_get_context_for_rag_without_record_ids(self, mock_service):
        """测试无记录ID时获取RAG上下文"""
        # 模拟混合搜索结果
        mock_service.search_hybrid = Mock(return_value={
            "combined_results": [
                {
                    "record": {
                        "id": 1,
                        "user_id": 1,
                        "content": "搜索结果内容",
                        "source_type": "text",
                        "created_at": "2024-01-01T00:00:00"
                    },
                    "similarity": 0.8,
                    "search_type": "vector"
                }
            ]
        })
        
        # 执行测试
        context = mock_service.get_context_for_rag(
            query="测试查询",
            user_id=1,
            context_limit=5
        )
        
        # 验证结果
        assert context["query"] == "测试查询"
        assert len(context["context_records"]) == 1
        assert "搜索结果内容" in context["context_text"]
        
        # 验证方法调用
        mock_service.search_hybrid.assert_called_once()
    
    def test_batch_process_embeddings_success(self, mock_service):
        """测试成功批量处理嵌入向量"""
        # 模拟单个记录处理
        mock_service.process_record_embedding = Mock(side_effect=[
            {"record_id": 1, "status": "completed", "embedding_id": "embedding_1"},
            {"record_id": 2, "status": "skipped", "embedding_id": "existing_embedding"},
            ProcessingException("处理失败")
        ])
        
        # 执行测试
        result = mock_service.batch_process_embeddings([1, 2, 3])
        
        # 验证结果
        assert result["total"] == 3
        assert result["completed"] == 1
        assert result["skipped"] == 1
        assert result["failed"] == 1
        assert len(result["details"]) == 3
    
    def test_get_embedding_stats(self, mock_service):
        """测试获取嵌入统计信息"""
        # 模拟用户记录
        mock_records = [
            Mock(embedding_id="embedding_1"),
            Mock(embedding_id="embedding_2"),
            Mock(embedding_id=None),  # 未处理
            Mock(embedding_id="embedding_3")
        ]
        
        mock_service.record_repo.get_by_user.return_value = mock_records
        
        # 执行测试
        stats = mock_service.get_embedding_stats(1)
        
        # 验证结果
        assert stats["user_id"] == 1
        assert stats["total_records"] == 4
        assert stats["processed_records"] == 3
        assert stats["unprocessed_records"] == 1
        assert stats["processing_rate"] == 0.75
        assert "vector_database" in stats
    
    def test_generate_embedding_empty_text(self, mock_service):
        """测试生成空文本的嵌入向量"""
        with pytest.raises(ProcessingException) as exc_info:
            mock_service._generate_embedding("")

        assert "向量生成失败" in str(exc_info.value)
    
    def test_calculate_text_similarity(self, mock_service):
        """测试计算文本相似度"""
        similarity = mock_service._calculate_text_similarity("测试 查询", "测试 内容")
        assert similarity == 1/3  # {测试} / {测试, 查询, 内容} = 1/3
    
    def test_merge_search_results(self, mock_service):
        """测试合并搜索结果"""
        vector_results = [
            {
                "record": {"id": 1, "content": "向量结果"},
                "similarity": 0.8,
                "search_type": "vector"
            }
        ]
        
        text_results = [
            {
                "record": {"id": 1, "content": "文本结果"},
                "similarity": 0.6,
                "search_type": "text"
            },
            {
                "record": {"id": 2, "content": "文本结果2"},
                "similarity": 0.7,
                "search_type": "text"
            }
        ]
        
        merged = mock_service._merge_search_results(vector_results, text_results)
        
        # 验证去重和合并
        assert len(merged) == 2
        
        # 验证ID为1的记录保留了向量搜索结果（相似度更高）
        id1_result = next(r for r in merged if r["record"]["id"] == 1)
        assert id1_result["similarity"] == 0.8
        assert id1_result["search_type"] == "vector"
    
    def test_deduplicate_records(self, mock_service):
        """测试记录去重"""
        records = [
            {"id": 1, "content": "记录1"},
            {"id": 2, "content": "记录2"},
            {"id": 1, "content": "重复记录1"},  # 重复ID
            {"id": 3, "content": "记录3"}
        ]
        
        unique = mock_service._deduplicate_records(records)
        
        assert len(unique) == 3
        assert all(record["id"] in [1, 2, 3] for record in unique)
    
    def test_build_context_text(self, mock_service):
        """测试构建上下文文本"""
        records = [
            {
                "id": 1,
                "source_type": "text",
                "content": "这是一个测试记录内容，用于验证上下文构建功能。"
            },
            {
                "id": 2,
                "source_type": "url",
                "content": "另一个测试记录内容，用于验证上下文构建功能。"
            }
        ]
        
        context_text = mock_service._build_context_text(records)
        
        assert "记录 1 (text):" in context_text
        assert "记录 2 (url):" in context_text
        assert "测试记录内容" in context_text
    
    def test_load_embedding_model_local(self, mock_service):
        """测试加载本地嵌入模型"""
        # 模拟本地模型路径存在
        with patch('services.embedding_service.settings') as mock_settings:
            mock_settings.LOCAL_MODEL_PATH = "C:/path/to/local/model"
            
            with patch('services.embedding_service.os.path.exists', return_value=True):
                with patch('sentence_transformers.SentenceTransformer') as mock_st:
                    mock_model = Mock()
                    mock_st.return_value = mock_model
                    
                    # 重新初始化服务以触发模型加载
                    service = EmbeddingService(Mock())
                    
                    # 验证模型加载
                    mock_st.assert_called_once_with("C:/path/to/local/model")
    
    def test_load_embedding_model_default(self, mock_service):
        """测试加载默认嵌入模型"""
        # 模拟本地模型路径不存在
        with patch('services.embedding_service.settings') as mock_settings:
            mock_settings.LOCAL_MODEL_PATH = None
            
            # 重新初始化服务
            service = EmbeddingService(Mock())
            
            # 验证使用默认模型
            assert hasattr(service.embedding_model, 'encode')
    
    def test_search_similar_records_with_filters(self, mock_service):
        """测试带过滤器的相似性搜索"""
        filters = {
            "source_type": "text",
            "time_range": {"start": "2024-01-01", "end": "2024-01-31"}
        }
        
        # 执行测试
        results = mock_service.search_similar_records(
            query="测试查询",
            user_id=1,
            filters=filters
        )
        
        # 验证过滤器传递
        call_args = mock_service.vector_db.search_similar.call_args
        assert call_args[1]["filters"]["source_type"] == "text"
        assert call_args[1]["filters"]["time_range"] == filters["time_range"]