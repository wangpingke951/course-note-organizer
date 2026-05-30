import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database.models import Base, User, Record, Note
from core.security import get_password_hash

class TestDatabaseModels:
    """数据库模型测试类"""
    
    def test_user_model(self, test_db):
        """测试用户模型"""
        # 创建用户
        user = User(
            username="test_user",
            email="test@example.com",
            hashed_password=get_password_hash("password123")
        )
        
        test_db.add(user)
        test_db.commit()
        
        # 验证用户数据
        assert user.id is not None
        assert user.username == "test_user"
        assert user.email == "test@example.com"
        assert user.is_active is True
        assert user.is_admin is False
        assert user.created_at is not None
        assert user.updated_at is not None
        
    def test_record_model(self, test_db):
        """测试记录模型"""
        # 创建用户
        user = User(
            username="record_user",
            email="record@example.com",
            hashed_password=get_password_hash("password123")
        )
        test_db.add(user)
        test_db.commit()
        
        # 创建记录
        record = Record(
            user_id=user.id,
            source_type="screenshot",
            content="这是截图OCR识别的内容",
            summary="截图内容摘要",
            tags=["学习", "截图"],
            metadata={"filename": "screenshot.png", "size": 1024}
        )
        
        test_db.add(record)
        test_db.commit()
        
        # 验证记录数据
        assert record.id is not None
        assert record.user_id == user.id
        assert record.source_type == "screenshot"
        assert record.content == "这是截图OCR识别的内容"
        assert record.summary == "截图内容摘要"
        assert record.tags == ["学习", "截图"]
        assert record.metadata == {"filename": "screenshot.png", "size": 1024}
        
    def test_note_model(self, test_db):
        """测试笔记模型"""
        # 创建用户
        user = User(
            username="note_user",
            email="note@example.com",
            hashed_password=get_password_hash("password123")
        )
        test_db.add(user)
        test_db.commit()
        
        # 创建笔记
        note = Note(
            user_id=user.id,
            title="测试笔记标题",
            content="# 这是笔记内容\n\nMarkdown格式的笔记内容",
            tags=["学习", "测试"],
            category="学习笔记"
        )
        
        test_db.add(note)
        test_db.commit()
        
        # 验证笔记数据
        assert note.id is not None
        assert note.user_id == user.id
        assert note.title == "测试笔记标题"
        assert note.content == "# 这是笔记内容\n\nMarkdown格式的笔记内容"
        assert note.tags == ["学习", "测试"]
        assert note.category == "学习笔记"
        assert note.is_template is False
        
    def test_note_record_relationship(self, test_db):
        """测试笔记-记录关联关系"""
        # 创建用户
        user = User(
            username="relation_user",
            email="relation@example.com",
            hashed_password=get_password_hash("password123")
        )
        test_db.add(user)
        test_db.commit()
        
        # 创建记录
        record = Record(
            user_id=user.id,
            source_type="url",
            content="网页内容",
            summary="网页摘要"
        )
        test_db.add(record)
        
        # 创建笔记
        note = Note(
            user_id=user.id,
            title="关联测试笔记",
            content="笔记内容"
        )
        test_db.add(note)
        test_db.commit()
        
        # 创建关联
        from database.models import NoteRecord
        note_record = NoteRecord(
            note_id=note.id,
            record_id=record.id,
            citation_info={"position": "开头"}
        )
        test_db.add(note_record)
        test_db.commit()
        
        # 验证关联关系
        assert note_record.note_id == note.id
        assert note_record.record_id == record.id
        assert note_record.citation_info == {"position": "开头"}
        
        # 验证反向关系
        assert len(note.note_records) == 1
        assert len(record.note_records) == 1
        assert note.note_records[0].record_id == record.id
        assert record.note_records[0].note_id == note.id

class TestRepositories:
    """仓储类测试"""
    
    def test_user_repository(self, test_db):
        """测试用户仓储"""
        from repositories.user_repository import UserRepository
        
        repo = UserRepository(test_db)
        
        # 创建用户
        user_data = {
            "username": "repo_user",
            "email": "repo@example.com",
            "hashed_password": get_password_hash("password123")
        }
        user = repo.create(user_data)
        
        # 测试查询
        retrieved_user = repo.get(user.id)
        assert retrieved_user.username == "repo_user"
        
        # 测试按用户名查询
        by_username = repo.get_by_username("repo_user")
        assert by_username.id == user.id
        
        # 测试更新
        updated_user = repo.update(user.id, {"username": "updated_user"})
        assert updated_user.username == "updated_user"
        
        # 测试删除
        result = repo.delete(user.id)
        assert result is True
        
        # 验证删除
        deleted_user = repo.get(user.id)
        assert deleted_user is None
        
    def test_record_repository(self, test_db):
        """测试记录仓储"""
        from repositories.user_repository import UserRepository
        from repositories.record_repository import RecordRepository
        
        user_repo = UserRepository(test_db)
        record_repo = RecordRepository(test_db)
        
        # 创建用户
        user = user_repo.create({
            "username": "record_repo_user",
            "email": "record_repo@example.com",
            "hashed_password": get_password_hash("password123")
        })
        
        # 创建记录
        record_data = {
            "user_id": user.id,
            "source_type": "file",
            "content": "文件内容",
            "summary": "文件摘要"
        }
        record = record_repo.create(record_data)
        
        # 测试按用户查询
        user_records = record_repo.get_by_user(user.id)
        assert len(user_records) == 1
        assert user_records[0].id == record.id
        
        # 测试按来源类型查询
        file_records = record_repo.get_by_source_type(user.id, "file")
        assert len(file_records) == 1
        assert file_records[0].id == record.id
        
        # 测试内容搜索
        search_results = record_repo.search_by_content(user.id, "文件")
        assert len(search_results) == 1
        assert search_results[0].id == record.id