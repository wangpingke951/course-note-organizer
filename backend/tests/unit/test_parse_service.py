import pytest
from unittest.mock import Mock, patch, MagicMock
from services.parse_service import ParseService
from database.models import User

class TestParseService:
    """解析服务测试类"""
    
    @pytest.fixture
    def mock_service(self, test_db):
        """模拟解析服务"""
        with patch('services.parse_service.RecordRepository') as mock_record_repo:
            mock_record_repository = Mock()
            mock_record_repo.return_value = mock_record_repository
            
            service = ParseService(test_db)
            service.record_repo = mock_record_repository
            
            yield service
    
    def test_parse_screenshot_success(self, mock_service, test_db):
        """测试成功解析截图"""
        # 创建测试用户
        user = User(
            username="test_user",
            email="test@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 模拟图像数据
        image_data = b"fake_image_data"
        
        # 模拟OCR结果
        with patch.object(mock_service, '_extract_text_from_image', return_value="从图像中提取的文本内容"):
            # 模拟记录创建
            mock_service.record_repo.create.return_value = Mock(
                id=1,
                user_id=user.id,
                source_type="screenshot",
                content="从图像中提取的文本内容",
                summary="从图像中提取的文本内容...",
                tags=["示例", "标签"],
                created_at=Mock(isoformat=lambda: "2024-01-01T00:00:00")
            )

            result = mock_service.parse_screenshot(
                image_data=image_data,
                user_id=user.id,
                metadata={"source": "test"}
            )

            assert result["id"] == 1
            assert result["source_type"] == "screenshot"
            assert "从图像中提取的文本内容" in result["content"]
            assert "summary" in result
            assert "tags" in result
    
    def test_parse_screenshot_empty_data(self, mock_service, test_db):
        """测试解析截图时数据为空"""
        user = User(
            username="empty_user",
            email="empty@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 测试空数据
        with pytest.raises(Exception, match="图像数据不能为空"):
            mock_service.parse_screenshot(
                image_data=b"",
                user_id=user.id
            )
    
    def test_parse_url_success(self, mock_service, test_db):
        """测试成功解析URL"""
        user = User(
            username="url_user",
            email="url@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 模拟网页请求和内容提取
        with patch.object(mock_service, '_fetch_webpage_content', return_value="<html><body>mock content</body></html>"), \
             patch.object(mock_service, '_extract_webpage_info', return_value=("测试网页", "这是网页内容", {})):

            # 模拟记录创建
            mock_service.record_repo.create.return_value = Mock(
                id=2,
                user_id=user.id,
                source_type="url",
                content="标题: 测试网页\n\n内容: 这是网页内容",
                summary="标题: 测试网页\n\n内容: 这是网页内容...",
                tags=["网页", "测试"],
                record_metadata={
                    "url": "https://example.com",
                    "title": "测试网页",
                    "open_graph": {}
                },
                created_at=Mock(isoformat=lambda: "2024-01-01T00:00:00")
            )

            result = mock_service.parse_url(
                url="https://example.com",
                user_id=user.id
            )
                
            assert result["id"] == 2
            assert result["source_type"] == "url"
            assert "测试网页" in result["content"]
            assert "metadata" in result
            assert result["metadata"]["url"] == "https://example.com"
    
    def test_parse_url_invalid_format(self, mock_service, test_db):
        """测试解析URL时格式无效"""
        user = User(
            username="invalid_url_user",
            email="invalid_url@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 测试无效URL
        with pytest.raises(Exception, match="无效的URL格式"):
            mock_service.parse_url(
                url="invalid-url",
                user_id=user.id
            )
    
    def test_parse_file_pdf_success(self, mock_service, test_db):
        """测试成功解析PDF文件"""
        user = User(
            username="pdf_user",
            email="pdf@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 模拟PDF数据
        file_data = b"fake_pdf_data"
        
        # 模拟PDF解析
        with patch.object(mock_service, '_parse_pdf_file', return_value="PDF文件内容"):
            # 模拟记录创建
            mock_service.record_repo.create.return_value = Mock(
                id=3,
                user_id=user.id,
                source_type="file",
                content="PDF文件内容",
                summary="PDF文件内容...",
                tags=["PDF", "文件"],
                record_metadata={
                    "filename": "test.pdf",
                    "file_size": len(file_data),
                    "file_type": "pdf"
                },
                created_at=Mock(isoformat=lambda: "2024-01-01T00:00:00")
            )
            
            result = mock_service.parse_file(
                file_data=file_data,
                filename="test.pdf",
                user_id=user.id
            )
            
            assert result["id"] == 3
            assert result["source_type"] == "file"
            assert "PDF文件内容" in result["content"]
            assert result["metadata"]["filename"] == "test.pdf"
            assert result["metadata"]["file_type"] == "pdf"
    
    def test_parse_file_docx_success(self, mock_service, test_db):
        """测试成功解析DOCX文件"""
        user = User(
            username="docx_user",
            email="docx@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 模拟DOCX数据
        file_data = b"fake_docx_data"
        
        # 模拟DOCX解析
        with patch.object(mock_service, '_parse_docx_file', return_value="DOCX文件内容"):
            # 模拟记录创建
            mock_service.record_repo.create.return_value = Mock(
                id=4,
                user_id=user.id,
                source_type="file",
                content="DOCX文件内容",
                summary="DOCX文件内容...",
                tags=["DOCX", "文件"],
                record_metadata={
                    "filename": "test.docx",
                    "file_size": len(file_data),
                    "file_type": "docx"
                },
                created_at=Mock(isoformat=lambda: "2024-01-01T00:00:00")
            )
            
            result = mock_service.parse_file(
                file_data=file_data,
                filename="test.docx",
                user_id=user.id
            )
            
            assert result["id"] == 4
            assert result["source_type"] == "file"
            assert "DOCX文件内容" in result["content"]
            assert result["metadata"]["filename"] == "test.docx"
    
    def test_parse_file_unsupported_format(self, mock_service, test_db):
        """测试解析不支持的文件格式"""
        user = User(
            username="unsupported_user",
            email="unsupported@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 测试不支持的文件格式
        with pytest.raises(Exception, match="不支持的文件格式"):
            mock_service.parse_file(
                file_data=b"fake_data",
                filename="test.xyz",
                user_id=user.id
            )
    
    def test_parse_voice_success(self, mock_service, test_db):
        """测试成功解析语音"""
        user = User(
            username="voice_user",
            email="voice@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 模拟音频数据
        audio_data = b"fake_audio_data"
        
        # 模拟记录创建
        mock_service.record_repo.create.return_value = Mock(
            id=5,
            user_id=user.id,
            source_type="voice",
            content="这是从语音中转录的模拟文本内容。由于语音识别功能未配置，这是示例文本。",
            summary="这是从语音中转录的模拟文本内容。由于语音识别功能未配置，这是示例文本。...",
            tags=["语音", "转录"],
            created_at=Mock(isoformat=lambda: "2024-01-01T00:00:00")
        )
        
        result = mock_service.parse_voice(
            audio_data=audio_data,
            user_id=user.id
        )
        
        assert result["id"] == 5
        assert result["source_type"] == "voice"
        assert "语音" in result["content"]
        assert "tags" in result
    
    def test_parse_voice_empty_data(self, mock_service, test_db):
        """测试解析语音时数据为空"""
        user = User(
            username="empty_voice_user",
            email="empty_voice@example.com",
            hashed_password="hashed_password"
        )
        test_db.add(user)
        test_db.commit()
        
        # 测试空数据
        with pytest.raises(Exception, match="音频数据不能为空"):
            mock_service.parse_voice(
                audio_data=b"",
                user_id=user.id
            )
    
    def test_preprocess_text(self, mock_service):
        """测试文本预处理"""
        # 测试正常文本
        text = "这是  测试  文本  \n\t包含多余空白"
        processed = mock_service._preprocess_text(text)
        assert "  " not in processed  # 没有多余空白
        
        # 测试空文本
        processed = mock_service._preprocess_text("")
        assert processed == ""
        
        # 测试包含控制字符的文本
        text_with_control = "文本\x00包含\x1f控制字符"
        processed = mock_service._preprocess_text(text_with_control)
        assert "\x00" not in processed
        assert "\x1f" not in processed
    
    def test_generate_summary_and_tags(self, mock_service):
        """测试生成摘要和标签"""
        # 测试长文本
        long_text = "这是一个很长的测试文本内容，用于测试摘要生成功能。这个文本应该被截断到合适的长度，并且生成相关的标签。这里添加更多内容使其超过100个字符以确保截断逻辑被触发并生成省略号。这里继续添加更多文字来确保长度绝对超过100个字符。"

        title, summary, tags = mock_service._generate_summary_and_tags(long_text)

        # 验证标题
        assert isinstance(title, str)
        assert len(title) > 0

        # 验证摘要长度
        assert len(summary) <= 103  # 100个字符 + "..."
        assert "..." in summary

        # 验证标签存在
        assert isinstance(tags, list)
        assert len(tags) > 0

        # 测试短文本
        short_text = "短文本"
        title, summary, tags = mock_service._generate_summary_and_tags(short_text)

        assert summary == "短文本"
        assert "..." not in summary
    
    def test_extract_keywords(self, mock_service):
        """测试关键词提取"""
        # 模拟jieba分词
        with patch('jieba.cut', return_value=["测试", "文本", "内容", "关键词", "提取"]):
            text = "这是一个测试文本内容，用于关键词提取功能测试。"
            keywords = mock_service._extract_keywords(text)

            assert isinstance(keywords, list)
            assert len(keywords) <= 5  # 最多5个标签

        # 测试jieba未安装的情况（直接调用，因jieba已安装，验证基本功能）
        keywords = mock_service._extract_keywords("测试文本")
        assert isinstance(keywords, list)
        assert len(keywords) > 0