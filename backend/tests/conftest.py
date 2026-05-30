import pytest
import sys
import os
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from main import app
from database.models import Base
from core.config import Settings

# 测试配置
TEST_DATABASE_URL = "sqlite:///./test.db"

@pytest.fixture(scope="session")
def test_settings():
    """测试配置"""
    return Settings(
        DATABASE_URL=TEST_DATABASE_URL,
        DEBUG=True,
        SECRET_KEY="test-secret-key",
    )

@pytest.fixture(scope="function")
def test_db():
    """测试数据库会话"""
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False}
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    # 创建所有表
    Base.metadata.create_all(bind=engine)
    
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        # 删除所有表
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client(test_db):
    """测试客户端"""
    # 覆盖依赖项
    def override_get_db():
        try:
            yield test_db
        finally:
            pass

    app.dependency_overrides = {}

    from database.session import get_db
    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    # 清理覆盖
    app.dependency_overrides.clear()

@pytest.fixture(scope="function")
def auth_headers():
    """认证头（测试用）"""
    return {
        "Authorization": "Bearer test-token"
    }