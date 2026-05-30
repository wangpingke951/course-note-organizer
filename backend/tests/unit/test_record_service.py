import pytest
from unittest.mock import Mock, patch
from services.record_service import RecordService
from database.models import User, Record

class TestRecordService:
    """记录管理服务测试类"""
    
    @pytest.fixture
    def mock_service(self, test_db):
        """模拟记录服务"""
        with patch('services.record_service.EmbeddingService') as mock_embedding:
            mock_embedding_service = Mock()
            mock_embedding.return_value = mock_embedding_service
            
            service = RecordService(test_db)
            service.embedding_service = mock_embedding_service
            
            yield service
    
    def test_create_record_success(self, mock_service, test_db):
        """测试成功创建记录"""
        # 创建测试用户
        user = User(
            username="test_user",
            email="test@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 测试创建记录
        record_data = {
            "user_id": user.id,
            "source_type": "screenshot",
            "content": "这是一个测试记录内容",
            "summary": "测试摘要",
            "tags": ["测试", "记录"],
            "metadata": {"file_name": "test.png"}
        }
        
        result = mock_service.create_record(**record_data)
        
        # 验证结果
        assert result["user_id"] == user.id
        assert result["sourceType"] == "screenshot"
        assert result["content"] == "这是一个测试记录内容"
        assert result["summary"] == "测试摘要"
        assert result["tags"] == ["测试", "记录"]
        assert "embedding_status" in result
        
        # 验证嵌入服务被调用
        mock_service.embedding_service.process_record_embedding.assert_called_once()
    
    def test_create_record_invalid_content(self, mock_service, test_db):
        """测试创建记录时内容为空"""
        user = User(
            username="test_user2",
            email="test2@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 测试空内容
        with pytest.raises(ValueError, match="记录内容不能为空"):
            mock_service.create_record(
                user_id=user.id,
                source_type="screenshot",
                content=""
            )
    
    def test_create_record_invalid_source_type(self, mock_service, test_db):
        """测试创建记录时来源类型无效"""
        user = User(
            username="test_user3",
            email="test3@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 测试无效来源类型
        with pytest.raises(ValueError, match="不支持的来源类型"):
            mock_service.create_record(
                user_id=user.id,
                source_type="invalid_type",
                content="测试内容"
            )
    
    def test_get_record_success(self, mock_service, test_db):
        """测试成功获取记录"""
        user = User(
            username="get_user",
            email="get@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 创建测试记录
        record = Record(
            user_id=user.id,
            source_type="url",
            content="测试记录内容",
            summary="测试摘要"
        )
        test_db.add(record)
        test_db.commit()
        
        # 获取记录
        result = mock_service.get_record(record.id, user.id)
        
        assert result["id"] == record.id
        assert result["user_id"] == user.id
        assert result["content"] == "测试记录内容"
    
    def test_get_record_not_found(self, mock_service, test_db):
        """测试获取不存在的记录"""
        user = User(
            username="notfound_user",
            email="notfound@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 获取不存在的记录
        result = mock_service.get_record(999, user.id)
        
        assert result is None
    
    def test_get_user_records(self, mock_service, test_db):
        """测试获取用户记录列表"""
        user = User(
            username="list_user",
            email="list@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 创建多个测试记录
        records = [
            Record(
                user_id=user.id,
                source_type="screenshot",
                content=f"记录{i}",
                summary=f"摘要{i}"
            )
            for i in range(5)
        ]
        test_db.add_all(records)
        test_db.commit()
        
        # 获取记录列表
        result = mock_service.get_user_records(
            user_id=user.id,
            page=1,
            page_size=3
        )
        
        assert len(result["records"]) == 3
        assert result["pagination"]["page"] == 1
        assert result["pagination"]["page_size"] == 3
        assert result["pagination"]["total_count"] == 5
    
    def test_update_record_success(self, mock_service, test_db):
        """测试成功更新记录"""
        user = User(
            username="update_user",
            email="update@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 创建测试记录
        record = Record(
            user_id=user.id,
            source_type="file",
            content="原始内容",
            summary="原始摘要"
        )
        test_db.add(record)
        test_db.commit()
        
        # 更新记录
        updates = {
            "content": "更新后的内容",
            "summary": "更新后的摘要",
            "tags": ["更新", "测试"]
        }
        
        result = mock_service.update_record(record.id, user.id, updates)
        
        assert result["content"] == "更新后的内容"
        assert result["summary"] == "更新后的摘要"
        assert result["tags"] == ["更新", "测试"]
        
        # 验证嵌入服务被调用（因为内容发生了变化）
        mock_service.embedding_service.process_record_embedding.assert_called_once()
    
    def test_update_record_invalid_fields(self, mock_service, test_db):
        """测试更新记录时字段无效"""
        user = User(
            username="invalid_update_user",
            email="invalid_update@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        record = Record(
            user_id=user.id,
            source_type="voice",
            content="测试内容"
        )
        test_db.add(record)
        test_db.commit()
        
        # 测试无效更新字段
        updates = {
            "source_type": "invalid",  # 不允许更新的字段
            "user_id": 999  # 不允许更新的字段
        }
        
        with pytest.raises(ValueError, match="没有有效的更新字段"):
            mock_service.update_record(record.id, user.id, updates)
    
    def test_delete_record_success(self, mock_service, test_db):
        """测试成功删除记录"""
        user = User(
            username="delete_user",
            email="delete@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        record = Record(
            user_id=user.id,
            source_type="url",
            content="要删除的记录"
        )
        test_db.add(record)
        test_db.commit()
        
        # 删除记录
        result = mock_service.delete_record(record.id, user.id)
        
        assert result is True
        
        # 验证记录已被删除
        deleted_record = test_db.query(Record).filter(Record.id == record.id).first()
        assert deleted_record is None
    
    def test_delete_record_not_found(self, mock_service, test_db):
        """测试删除不存在的记录"""
        user = User(
            username="delete_notfound_user",
            email="delete_notfound@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 删除不存在的记录
        result = mock_service.delete_record(999, user.id)
        
        assert result is False
    
    def test_batch_create_records(self, mock_service, test_db):
        """测试批量创建记录"""
        user = User(
            username="batch_user",
            email="batch@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 批量创建记录数据
        records_data = [
            {
                "source_type": "screenshot",
                "content": f"批量记录{i}",
                "summary": f"批量摘要{i}"
            }
            for i in range(3)
        ]
        
        result = mock_service.batch_create_records(user.id, records_data)
        
        assert result["total"] == 3
        assert result["success"] == 3
        assert result["failed"] == 0
        assert len(result["created_records"]) == 3
    
    def test_batch_create_records_with_errors(self, mock_service, test_db):
        """测试批量创建记录时包含错误"""
        user = User(
            username="batch_error_user",
            email="batch_error@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 包含无效数据的批量记录
        records_data = [
            {
                "source_type": "screenshot",
                "content": "有效记录"
            },
            {
                "source_type": "screenshot"
                # 缺少content字段
            },
            {
                "content": "只有内容"
                # 缺少source_type字段
            }
        ]
        
        result = mock_service.batch_create_records(user.id, records_data)
        
        assert result["total"] == 3
        assert result["success"] == 1
        assert result["failed"] == 2
        assert len(result["errors"]) == 2
    
    def test_search_records(self, mock_service, test_db):
        """测试搜索记录"""
        user = User(
            username="search_user",
            email="search@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 模拟向量搜索结果
        mock_service.embedding_service.search_similar_records.return_value = [
            {
                "record": {
                    "id": 1,
                    "user_id": user.id,
                    "content": "相似记录1",
                    "source_type": "screenshot"
                },
                "similarity": 0.9
            }
        ]
        
        result = mock_service.search_records(
            user_id=user.id,
            query="测试查询",
            page=1,
            page_size=10
        )
        
        assert len(result["results"]) == 1
        assert result["results"][0]["search_type"] == "vector"
        assert result["results"][0]["similarity"] == 0.9
    
    def test_get_record_statistics(self, mock_service, test_db):
        """测试获取记录统计信息"""
        user = User(
            username="stats_user",
            email="stats@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 创建不同来源类型的记录
        records = [
            Record(
                user_id=user.id,
                source_type="screenshot",
                content="截图记录",
                tags=["截图", "测试"]
            ),
            Record(
                user_id=user.id,
                source_type="url",
                content="网页记录",
                tags=["网页", "测试"]
            ),
            Record(
                user_id=user.id,
                source_type="file",
                content="文件记录",
                tags=["文件"],
                embedding_id="embedding_1"  # 已处理嵌入向量
            )
        ]
        test_db.add_all(records)
        test_db.commit()
        
        # 获取统计信息
        statistics = mock_service.get_record_statistics(user.id)
        
        assert statistics["total_records"] == 3
        assert "source_distribution" in statistics
        assert "recent_activity" in statistics
        assert "embedding_status" in statistics
        assert "tags_summary" in statistics
        
        # 验证来源分布
        assert statistics["source_distribution"]["screenshot"] == 1
        assert statistics["source_distribution"]["url"] == 1
        assert statistics["source_distribution"]["file"] == 1
        
        # 验证嵌入状态
        assert statistics["embedding_status"]["processed"] == 1
        assert statistics["embedding_status"]["unprocessed"] == 2
        
        # 验证标签统计
        assert statistics["tags_summary"]["total_unique_tags"] == 4
        assert len(statistics["tags_summary"]["top_tags"]) <= 10