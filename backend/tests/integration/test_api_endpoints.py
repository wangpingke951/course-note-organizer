"""集成测试：标签管理、仪表盘、导出服务API端点"""

import pytest
from fastapi.testclient import TestClient
from database.models import Note, User, Tag


class TestTagsAPI:
    """标签管理API测试"""

    def test_get_tags_empty(self, client: TestClient):
        """测试获取空标签列表"""
        response = client.get("/api/v1/tags")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"] == []

    def test_create_tag(self, client: TestClient):
        """测试创建标签"""
        response = client.post("/api/v1/tags", json={"name": "测试标签"})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["name"] == "测试标签"

    def test_create_tag_duplicate(self, client: TestClient):
        """测试创建重复标签"""
        client.post("/api/v1/tags", json={"name": "测试标签"})
        response = client.post("/api/v1/tags", json={"name": "测试标签"})
        assert response.status_code == 400
        assert "已存在" in response.text

    def test_create_tag_empty_name(self, client: TestClient):
        """测试创建空名称标签"""
        response = client.post("/api/v1/tags", json={"name": ""})
        assert response.status_code == 400

    def test_get_tags_popular(self, client: TestClient):
        """测试获取热门标签"""
        client.post("/api/v1/tags", json={"name": "Python"})
        client.post("/api/v1/tags", json={"name": "FastAPI"})
        response = client.get("/api/v1/tags?popular=true")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 2

    def test_delete_tag(self, client: TestClient):
        """测试删除标签"""
        create_resp = client.post("/api/v1/tags", json={"name": "待删除标签"})
        tag_id = create_resp.json()["data"]["id"]

        response = client.delete(f"/api/v1/tags/{tag_id}")
        assert response.status_code == 200
        assert response.json()["success"] is True

    def test_delete_tag_not_found(self, client: TestClient):
        """测试删除不存在的标签"""
        response = client.delete("/api/v1/tags/9999")
        assert response.status_code == 404


class TestDashboardAPI:
    """仪表盘API测试"""

    def test_get_dashboard_empty(self, client: TestClient, test_db):
        """测试获取空仪表盘数据"""
        response = client.get("/api/v1/dashboard")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        stats = data["data"]["stats"]
        assert stats["totalRecords"] == 0
        assert stats["totalNotes"] == 0
        assert stats["aiUsage"] == 0
        assert data["data"]["recentActivities"] == []

    def test_get_dashboard_with_data(self, client: TestClient, test_db):
        """测试有数据时的仪表盘"""
        user = User(
            username="dash_user", email="dash@example.com",
            hashed_password="hashed"
        )
        test_db.add(user)
        test_db.commit()

        note = Note(
            user_id=user.id, title="测试笔记", content="测试内容"
        )
        test_db.add(note)
        test_db.commit()

        response = client.get("/api/v1/dashboard")
        data = response.json()
        assert data["success"] is True
        stats = data["data"]["stats"]
        assert stats["totalNotes"] >= 1
        assert len(data["data"]["recentActivities"]) >= 1


class TestExportAPI:
    """导出服务API测试"""

    def test_export_missing_note_id(self, client: TestClient):
        """测试缺少笔记ID"""
        response = client.post("/api/v1/export", json={})
        assert response.status_code == 400
        assert "缺少笔记ID" in response.text

    def test_export_note_not_found(self, client: TestClient):
        """测试导出不存在的笔记"""
        response = client.post("/api/v1/export", json={"note_id": 9999})
        assert response.status_code == 404

    def test_export_unsupported_format(self, client: TestClient, test_db):
        """测试不支持的导出格式"""
        user = User(
            username="export_user1", email="export1@example.com",
            hashed_password="hashed"
        )
        test_db.add(user)
        test_db.commit()
        note = Note(user_id=user.id, title="测试", content="内容")
        test_db.add(note)
        test_db.commit()

        response = client.post("/api/v1/export", json={
            "note_id": note.id, "format": "pdf"
        })
        assert response.status_code == 400
        assert "不支持的导出格式" in response.text

    def test_export_markdown(self, client: TestClient, test_db):
        """测试导出Markdown格式"""
        user = User(
            username="export_user2", email="export2@example.com",
            hashed_password="hashed"
        )
        test_db.add(user)
        test_db.commit()
        note = Note(
            user_id=user.id, title="测试笔记", content="## 标题\n这是内容",
            category="学习", tags=["测试"]
        )
        test_db.add(note)
        test_db.commit()

        response = client.post("/api/v1/export", json={
            "note_id": note.id, "format": "markdown"
        })
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["format"] == "markdown"
        assert data["filename"] == "测试笔记.md"
        assert "测试笔记" in data["content"]
        assert "## 标题" in data["content"]

    def test_export_text(self, client: TestClient, test_db):
        """测试导出纯文本格式"""
        user = User(
            username="export_user3", email="export3@example.com",
            hashed_password="hashed"
        )
        test_db.add(user)
        test_db.commit()
        note = Note(
            user_id=user.id, title="文本笔记", content="纯文本内容"
        )
        test_db.add(note)
        test_db.commit()

        response = client.post("/api/v1/export", json={
            "note_id": note.id, "format": "text"
        })
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["format"] == "text"
        assert data["filename"] == "文本笔记.txt"
        assert "标题: 文本笔记" in data["content"]

    def test_export_batch_empty(self, client: TestClient):
        """测试批量导出空列表"""
        response = client.post("/api/v1/export/batch", json={
            "note_ids": []
        })
        assert response.status_code == 400

    def test_export_batch_success(self, client: TestClient, test_db):
        """测试批量导出成功"""
        user = User(
            username="batch_user", email="batch@example.com",
            hashed_password="hashed"
        )
        test_db.add(user)
        test_db.commit()

        notes = [
            Note(user_id=user.id, title=f"笔记{i}", content=f"内容{i}")
            for i in range(3)
        ]
        test_db.add_all(notes)
        test_db.commit()

        response = client.post("/api/v1/export/batch", json={
            "note_ids": [n.id for n in notes], "format": "markdown"
        })
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["total_count"] == 3
        assert data["format"] == "markdown"
        assert len(data["files"]) == 3
