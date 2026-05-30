import pytest
from unittest.mock import Mock, patch
from services.note_service import NoteService
from database.models import User, Note, Record

class TestNoteService:
    """笔记管理服务测试类"""
    
    @pytest.fixture
    def mock_service(self, test_db):
        """模拟笔记服务"""
        with patch('services.note_service.RecordRepository') as mock_record_repo:
            mock_record_repository = Mock()
            mock_record_repo.return_value = mock_record_repository
            
            service = NoteService(test_db)
            service.record_repo = mock_record_repository
            
            yield service
    
    def test_create_note_success(self, mock_service, test_db):
        """测试成功创建笔记"""
        # 创建测试用户
        user = User(
            username="test_user",
            email="test@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 测试创建笔记
        note_data = {
            "user_id": user.id,
            "title": "测试笔记标题",
            "content": "这是测试笔记内容",
            "category": "学习笔记",
            "tags": ["测试", "笔记"],
            "is_template": False
        }
        
        result = mock_service.create_note(**note_data)
        
        # 验证结果
        assert result["user_id"] == user.id
        assert result["title"] == "测试笔记标题"
        assert result["content"] == "这是测试笔记内容"
        assert result["category"] == "学习笔记"
        assert result["tags"] == ["测试", "笔记"]
        assert result["is_template"] == False
        assert "linked_records_count" in result
    
    def test_create_note_invalid_title(self, mock_service, test_db):
        """测试创建笔记时标题为空"""
        user = User(
            username="test_user2",
            email="test2@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 测试空标题
        with pytest.raises(Exception, match="笔记标题不能为空"):
            mock_service.create_note(
                user_id=user.id,
                title="",
                content="测试内容"
            )
    
    def test_create_note_invalid_content(self, mock_service, test_db):
        """测试创建笔记时内容为空"""
        user = User(
            username="test_user3",
            email="test3@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 测试空内容
        with pytest.raises(Exception, match="笔记内容不能为空"):
            mock_service.create_note(
                user_id=user.id,
                title="测试标题",
                content=""
            )
    
    def test_get_note_success(self, mock_service, test_db):
        """测试成功获取笔记"""
        user = User(
            username="get_user",
            email="get@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 创建测试笔记
        note = Note(
            user_id=user.id,
            title="测试笔记",
            content="测试笔记内容",
            category="学习"
        )
        test_db.add(note)
        test_db.commit()
        
        # 获取笔记
        result = mock_service.get_note(note.id, user.id)
        
        assert result["id"] == note.id
        assert result["user_id"] == user.id
        assert result["title"] == "测试笔记"
        assert result["content"] == "测试笔记内容"
        assert "linked_records" in result
    
    def test_get_note_not_found(self, mock_service, test_db):
        """测试获取不存在的笔记"""
        user = User(
            username="notfound_user",
            email="notfound@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 获取不存在的笔记
        with pytest.raises(Exception, match="笔记不存在"):
            mock_service.get_note(999, user.id)
    
    def test_get_user_notes(self, mock_service, test_db):
        """测试获取用户笔记列表"""
        user = User(
            username="list_user",
            email="list@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 创建多个测试笔记
        notes = [
            Note(
                user_id=user.id,
                title=f"笔记{i}",
                content=f"笔记内容{i}",
                category="学习"
            )
            for i in range(5)
        ]
        test_db.add_all(notes)
        test_db.commit()
        
        # 获取笔记列表
        result = mock_service.get_user_notes(
            user_id=user.id,
            page=1,
            page_size=3
        )
        
        assert len(result["notes"]) == 3
        assert result["pagination"]["page"] == 1
        assert result["pagination"]["page_size"] == 3
        assert result["pagination"]["total_count"] == 5
    
    def test_update_note_success(self, mock_service, test_db):
        """测试成功更新笔记"""
        user = User(
            username="update_user",
            email="update@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 创建测试笔记
        note = Note(
            user_id=user.id,
            title="原始标题",
            content="原始内容",
            category="原始分类"
        )
        test_db.add(note)
        test_db.commit()
        
        # 更新笔记
        updates = {
            "title": "更新后的标题",
            "content": "更新后的内容",
            "tags": ["更新", "测试"]
        }
        
        result = mock_service.update_note(note.id, user.id, updates)
        
        assert result["title"] == "更新后的标题"
        assert result["content"] == "更新后的内容"
        assert result["tags"] == ["更新", "测试"]
    
    def test_update_note_invalid_fields(self, mock_service, test_db):
        """测试更新笔记时字段无效"""
        user = User(
            username="invalid_update_user",
            email="invalid_update@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        note = Note(
            user_id=user.id,
            title="测试笔记",
            content="测试内容"
        )
        test_db.add(note)
        test_db.commit()
        
        # 测试无效更新字段
        updates = {
            "user_id": 999,  # 不允许更新的字段
            "created_at": "2023-01-01"  # 不允许更新的字段
        }
        
        with pytest.raises(Exception, match="没有有效的更新字段"):
            mock_service.update_note(note.id, user.id, updates)
    
    def test_delete_note_success(self, mock_service, test_db):
        """测试成功删除笔记"""
        user = User(
            username="delete_user",
            email="delete@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        note = Note(
            user_id=user.id,
            title="要删除的笔记",
            content="测试内容"
        )
        test_db.add(note)
        test_db.commit()
        
        # 删除笔记
        result = mock_service.delete_note(note.id, user.id)
        
        assert result is True
        
        # 验证笔记已被删除
        deleted_note = test_db.query(Note).filter(Note.id == note.id).first()
        assert deleted_note is None
    
    def test_delete_note_not_found(self, mock_service, test_db):
        """测试删除不存在的笔记"""
        user = User(
            username="delete_notfound_user",
            email="delete_notfound@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 删除不存在的笔记
        with pytest.raises(Exception, match="笔记不存在"):
            mock_service.delete_note(999, user.id)
    
    def test_link_records_to_note(self, mock_service, test_db):
        """测试关联记录到笔记"""
        user = User(
            username="link_user",
            email="link@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 创建测试笔记和记录
        note = Note(
            user_id=user.id,
            title="测试笔记",
            content="测试内容"
        )
        test_db.add(note)
        test_db.commit()
        
        records = [
            Record(
                user_id=user.id,
                source_type="screenshot",
                content=f"记录{i}"
            )
            for i in range(3)
        ]
        test_db.add_all(records)
        test_db.commit()
        
        # 关联记录
        record_ids = [r.id for r in records]
        result = mock_service.link_records_to_note(note.id, user.id, record_ids)
        
        assert result["note_id"] == note.id
        assert result["linked_records_count"] == 3
        assert "total_linked_records" in result
    
    def test_get_note_statistics(self, mock_service, test_db):
        """测试获取笔记统计信息"""
        user = User(
            username="stats_user",
            email="stats@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 创建不同分类的笔记
        notes = [
            Note(
                user_id=user.id,
                title="学习笔记1",
                content="学习内容1",
                category="学习",
                tags=["学习", "笔记"]
            ),
            Note(
                user_id=user.id,
                title="工作笔记1",
                content="工作内容1",
                category="工作",
                tags=["工作", "笔记"]
            ),
            Note(
                user_id=user.id,
                title="模板笔记",
                content="模板内容",
                category="模板",
                tags=["模板"],
                is_template=True
            )
        ]
        test_db.add_all(notes)
        test_db.commit()
        
        # 获取统计信息
        statistics = mock_service.get_note_statistics(user.id)
        
        assert statistics["total_notes"] == 3
        assert "category_distribution" in statistics
        assert "tags_summary" in statistics
        assert "recent_activity" in statistics
        assert "template_count" in statistics
        
        # 验证分类分布
        assert statistics["category_distribution"]["学习"] == 1
        assert statistics["category_distribution"]["工作"] == 1
        assert statistics["category_distribution"]["模板"] == 1
        
        # 验证模板统计
        assert statistics["template_count"] == 1
        assert statistics["regular_note_count"] == 2
        
        # 验证标签统计
        assert statistics["tags_summary"]["total_unique_tags"] == 4
        assert len(statistics["tags_summary"]["top_tags"]) <= 10