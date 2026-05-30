import pytest
import asyncio
from datetime import datetime
from unittest.mock import Mock, patch, AsyncMock
from sqlalchemy.orm import Session
from services.ai_service import AIService
from database.models import User, Record, Note
from core.exceptions import ValidationException, ProcessingException

class TestAIService:
    
    @pytest.fixture
    def mock_db(self):
        """创建模拟数据库会话"""
        return Mock(spec=Session)
    
    @pytest.fixture
    def mock_service(self, mock_db):
        """创建模拟服务实例"""
        # 使用patch来避免真实模型加载
        with patch('services.ai_service.EmbeddingService') as mock_embedding_service:
            with patch('services.ai_service.RecordRepository') as mock_record_repo:
                with patch('services.ai_service.NoteRepository') as mock_note_repo:
                    # 创建模拟实例
                    service = AIService(mock_db)
                    
                    # 设置模拟依赖
                    service.embedding_service = Mock()
                    service.record_repo = Mock()
                    service.note_repo = Mock()
                    
                    return service
    
    @pytest.mark.asyncio
    async def test_organize_notes_success(self, mock_service):
        """测试成功组织笔记"""
        # 模拟记录数据
        mock_records = [
            {
                "id": 1,
                "content": "测试记录内容1",
                "source_type": "text",
                "summary": "测试摘要1",
                "tags": ["测试", "标签1"],
                "created_at": "2024-01-01T00:00:00"
            },
            {
                "id": 2,
                "content": "测试记录内容2",
                "source_type": "url",
                "summary": "测试摘要2",
                "tags": ["测试", "标签2"],
                "created_at": "2024-01-02T00:00:00"
            }
        ]
        
        # 模拟方法调用
        mock_service._get_records_by_ids = Mock(return_value=mock_records)
        mock_service._get_organization_context = Mock(return_value={
            "context_records": [],
            "context_text": ""
        })
        
        # 模拟流式响应
        async def mock_stream_response(prompt, model):
            yield {"type": "thinking", "content": "正在分析...", "completed": False}
            yield {"type": "content", "content": "组织后的内容", "completed": False}
            yield {"type": "completed", "content": "", "completed": True}
        
        mock_service._stream_ai_response = mock_stream_response
        
        # 执行测试
        chunks = []
        async for chunk in mock_service.organize_notes(
            record_ids=[1, 2],
            user_id=1,
            template_name="default",
            instructions="请帮我整理"
        ):
            chunks.append(chunk)
        
        # 验证结果
        assert len(chunks) == 3
        assert chunks[0]["type"] == "thinking"
        assert chunks[1]["type"] == "content"
        assert chunks[2]["type"] == "completed"
        
        # 验证方法调用
        mock_service._get_records_by_ids.assert_called_once_with([1, 2], 1)
        mock_service._get_organization_context.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_organize_notes_empty_records(self, mock_service):
        """测试组织空记录列表"""
        mock_service._get_records_by_ids = Mock(return_value=[])

        chunks = []
        async for chunk in mock_service.organize_notes(
            record_ids=[],
            user_id=1
        ):
            chunks.append(chunk)
        
        # 应该返回错误
        assert len(chunks) == 1
        assert chunks[0]["type"] == "error"
        assert "请选择要组织的记录" in chunks[0]["content"]
    
    @pytest.mark.asyncio
    async def test_organize_notes_no_records_found(self, mock_service):
        """测试组织不存在的记录"""
        mock_service._get_records_by_ids = Mock(return_value=[])

        chunks = []
        async for chunk in mock_service.organize_notes(
            record_ids=[999],
            user_id=1
        ):
            chunks.append(chunk)
        
        # 应该返回错误
        assert len(chunks) == 1
        assert chunks[0]["type"] == "error"
        assert "未找到指定的记录" in chunks[0]["content"]
    
    @pytest.mark.asyncio
    async def test_generate_note_from_template_success(self, mock_service):
        """测试基于模板生成笔记成功"""
        # 模拟模板配置
        mock_template = {
            "name": "weekly_report",
            "system_prompt": "生成周报",
            "default_title": "周报",
            "output_format": "Markdown"
        }
        
        # 模拟方法调用
        mock_service._get_template_config = Mock(return_value=mock_template)
        mock_service._get_recent_records = Mock(return_value=[
            {"id": 1, "content": "最近记录", "source_type": "text", "created_at": "2024-01-01T00:00:00"}
        ])
        
        # 模拟AI调用
        mock_service._call_ai_model = AsyncMock(return_value="生成的笔记内容")
        
        # 模拟笔记创建
        mock_note = Mock()
        mock_note.id = 1
        mock_note.title = "周报"
        mock_note.content = "生成的笔记内容"
        mock_service.note_repo.create.return_value = mock_note
        
        # 执行测试
        result = await mock_service.generate_note_from_template(
            template_name="weekly_report",
            user_id=1,
            parameters={"period": "本周"}
        )
        
        # 验证结果
        assert result["note_id"] == 1
        assert result["title"] == "周报"
        assert result["content"] == "生成的笔记内容"
        assert result["template"] == "weekly_report"
        
        # 验证方法调用
        mock_service._get_template_config.assert_called_once_with("weekly_report")
        mock_service._get_recent_records.assert_called_once_with(1, limit=10)
        mock_service._call_ai_model.assert_called_once()
        mock_service.note_repo.create.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_summarize_records_success(self, mock_service):
        """测试成功总结记录"""
        # 模拟记录数据
        mock_records = [
            {
                "id": 1,
                "content": "需要总结的长文本内容",
                "source_type": "text",
                "created_at": "2024-01-01T00:00:00"
            }
        ]
        
        # 模拟方法调用
        mock_service._get_records_by_ids = Mock(return_value=mock_records)
        mock_service._call_ai_model = AsyncMock(return_value="总结后的内容")
        
        # 执行测试
        result = await mock_service.summarize_records(
            record_ids=[1],
            user_id=1,
            summary_type="brief"
        )
        
        # 验证结果
        assert result["summary_type"] == "brief"
        assert result["summary"] == "总结后的内容"
        assert result["records_count"] == 1
        assert result["model"] == "zhipu"
        
        # 验证方法调用
        mock_service._get_records_by_ids.assert_called_once_with([1], 1)
        mock_service._call_ai_model.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_extract_keywords_success(self, mock_service):
        """测试成功提取关键词"""
        test_text = "这是一段需要提取关键词的文本内容"
        
        # 模拟AI调用返回JSON格式的关键词
        mock_response = '["关键词1", "关键词2", "关键词3"]'
        mock_service._call_ai_model = AsyncMock(return_value=mock_response)
        
        # 执行测试
        keywords = await mock_service.extract_keywords(
            text=test_text,
            max_keywords=5
        )
        
        # 验证结果
        assert len(keywords) == 3
        assert "关键词1" in keywords
        assert "关键词2" in keywords
        assert "关键词3" in keywords
        
        # 验证方法调用
        mock_service._call_ai_model.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_extract_keywords_empty_text(self, mock_service):
        """测试提取空文本的关键词"""
        with pytest.raises(ProcessingException) as exc_info:
            await mock_service.extract_keywords(text="", max_keywords=5)

        assert "文本内容不能为空" in str(exc_info.value)
    
    def test_get_available_models(self, mock_service):
        """测试获取可用模型列表"""
        models = mock_service.get_available_models()
        
        # 验证返回的模型列表
        assert len(models) > 0
        
        # 检查模型信息结构
        for model in models:
            assert "name" in model
            assert "provider" in model
            assert "description" in model
            assert "max_tokens" in model
            assert "supports_streaming" in model
    
    def test_get_available_templates(self, mock_service):
        """测试获取可用模板列表"""
        templates = mock_service.get_available_templates()
        
        # 验证返回的模板列表
        assert len(templates) > 0
        
        # 检查模板信息结构
        for template in templates:
            assert "name" in template
            assert "description" in template
            assert "category" in template
            assert "fields" in template
    
    def test_get_ai_usage_stats(self, mock_service):
        """测试获取AI使用统计"""
        # 模拟AI生成的笔记
        mock_notes = [
            Mock(
                note_metadata={
                    "generated_by": "ai",
                    "model_used": "zhipu",
                    "template": "weekly_report"
                },
                created_at=datetime.utcnow()
            ),
            Mock(
                note_metadata={
                    "generated_by": "ai",
                    "model_used": "xinghuo",
                    "template": "meeting_minutes"
                },
                created_at=datetime.utcnow()
            )
        ]
        
        mock_service.note_repo.get_by_user_and_metadata.return_value = mock_notes
        
        # 执行测试
        stats = mock_service.get_ai_usage_stats(user_id=1)
        
        # 验证统计信息
        assert stats["user_id"] == 1
        assert stats["total_ai_notes"] == 2
        assert "zhipu" in stats["models_used"]
        assert "xinghuo" in stats["models_used"]
        assert "weekly_report" in stats["templates_used"]
        assert "meeting_minutes" in stats["templates_used"]
    
    def test_get_ai_usage_stats_no_notes(self, mock_service):
        """测试获取无AI笔记的使用统计"""
        mock_service.note_repo.get_by_user_and_metadata.return_value = []
        
        stats = mock_service.get_ai_usage_stats(user_id=1)
        
        assert stats["total_ai_notes"] == 0
        assert stats["models_used"] == {}
        assert stats["templates_used"] == {}
        assert stats["recent_activity"] == 0
    
    def test_select_model_with_name(self, mock_service):
        """测试按名称选择模型"""
        model = mock_service._select_model("zhipu")
        
        assert model["name"] == "zhipu"
        assert model["provider"] == "智谱AI"
    
    def test_select_model_default(self, mock_service):
        """测试选择默认模型"""
        model = mock_service._select_model()
        
        # 应该返回默认模型
        assert model["name"] == "zhipu"  # 根据配置，zhipu是默认模型
    
    def test_select_model_invalid_name(self, mock_service):
        """测试选择不存在的模型名称"""
        model = mock_service._select_model("invalid_model")
        
        # 应该返回默认模型
        assert model["name"] == "zhipu"  # 回退到默认模型
    
    def test_get_records_by_ids(self, mock_service):
        """测试根据ID获取记录"""
        # 模拟记录查询
        mock_record = Mock()
        mock_record.id = 1
        mock_record.content = "测试内容"
        mock_record.source_type = "text"
        mock_record.summary = "测试摘要"
        mock_record.tags = ["测试"]
        mock_record.created_at.isoformat.return_value = "2024-01-01T00:00:00"
        
        mock_service.record_repo.get_by_id_and_user.return_value = mock_record
        
        # 执行测试
        records = mock_service._get_records_by_ids([1], 1)
        
        # 验证结果
        assert len(records) == 1
        assert records[0]["id"] == 1
        assert records[0]["content"] == "测试内容"
        assert records[0]["source_type"] == "text"
        
        # 验证方法调用
        mock_service.record_repo.get_by_id_and_user.assert_called_once_with(1, 1)
    
    def test_get_records_by_ids_not_found(self, mock_service):
        """测试获取不存在的记录"""
        mock_service.record_repo.get_by_id_and_user.return_value = None
        
        records = mock_service._get_records_by_ids([999], 1)
        
        assert len(records) == 0
    
    def test_get_recent_records(self, mock_service):
        """测试获取最近记录"""
        # 模拟记录查询
        mock_record = Mock()
        mock_record.id = 1
        mock_record.content = "最近内容"
        mock_record.source_type = "text"
        mock_record.created_at.isoformat.return_value = "2024-01-01T00:00:00"
        
        mock_service.record_repo.get_by_user.return_value = [mock_record]
        
        # 执行测试
        records = mock_service._get_recent_records(1, 5)
        
        # 验证结果
        assert len(records) == 1
        assert records[0]["id"] == 1
        assert records[0]["content"] == "最近内容"
        
        # 验证方法调用
        mock_service.record_repo.get_by_user.assert_called_once_with(1, limit=5)
    
    def test_get_organization_context(self, mock_service):
        """测试获取组织上下文"""
        # 模拟记录数据
        mock_records = [
            {"id": 1, "content": "测试内容", "source_type": "text", "created_at": "2024-01-01T00:00:00"}
        ]
        
        # 模拟嵌入服务调用
        mock_context = {
            "context_records": [
                {"id": 2, "content": "相关记录", "source_type": "url", "created_at": "2024-01-02T00:00:00"}
            ],
            "context_text": "相关上下文"
        }
        
        mock_service.embedding_service.get_context_for_rag.return_value = mock_context
        
        # 执行测试
        context = mock_service._get_organization_context(mock_records, 1)
        
        # 验证结果
        assert context["context_records"] == mock_context["context_records"]
        assert context["context_text"] == "相关上下文"
        
        # 验证方法调用
        mock_service.embedding_service.get_context_for_rag.assert_called_once()
    
    def test_get_organization_context_fallback(self, mock_service):
        """测试获取组织上下文失败时的回退"""
        # 模拟记录数据
        mock_records = [
            {"id": 1, "content": "测试内容", "source_type": "text", "created_at": "2024-01-01T00:00:00"}
        ]
        
        # 模拟嵌入服务调用失败
        mock_service.embedding_service.get_context_for_rag.side_effect = Exception("RAG失败")
        
        # 执行测试
        context = mock_service._get_organization_context(mock_records, 1)
        
        # 验证回退结果
        assert context["context_records"] == []
        assert context["context_text"] == ""
    
    def test_build_organization_prompt(self, mock_service):
        """测试构建组织提示词"""
        # 模拟记录数据
        mock_records = [
            {
                "id": 1,
                "content": "主要记录内容",
                "source_type": "text",
                "created_at": "2024-01-01T00:00:00"
            }
        ]
        
        # 模拟上下文
        mock_context = {
            "context_records": [
                {
                    "id": 2,
                    "content": "相关上下文记录内容",
                    "source_type": "url",
                    "created_at": "2024-01-02T00:00:00"
                }
            ],
            "context_text": "相关上下文"
        }
        
        # 模拟模板配置
        mock_template = {
            "system_prompt": "系统指令",
            "user_prompt": "用户指令",
            "output_format": "输出格式"
        }
        
        mock_service._get_template_config = Mock(return_value=mock_template)
        
        # 执行测试
        prompt = mock_service._build_organization_prompt(
            records=mock_records,
            context=mock_context,
            template_name="default",
            instructions="自定义指令"
        )
        
        # 验证提示词内容
        assert "# 笔记智能组织任务" in prompt
        assert "系统指令" in prompt
        assert "自定义指令" in prompt  # 应该使用自定义指令而不是模板的用户指令
        assert "主要记录内容" in prompt
        assert "相关上下文记录内容" in prompt
        assert "输出格式" in prompt
    
    @pytest.mark.asyncio
    async def test_mock_stream_response(self, mock_service):
        """测试模拟流式响应"""
        chunks = []
        async for chunk in mock_service._mock_stream_response("测试提示词"):
            chunks.append(chunk)
        
        # 验证流式响应结构
        assert len(chunks) >= 3
        
        # 检查响应类型
        response_types = [chunk["type"] for chunk in chunks]
        assert "thinking" in response_types
        assert "organizing" in response_types
        assert "content" in response_types
        assert "completed" in response_types
    
    def test_parse_keywords_response_json(self, mock_service):
        """测试解析JSON格式的关键词响应"""
        json_response = '["关键词1", "关键词2", "关键词3"]'
        
        keywords = mock_service._parse_keywords_response(json_response)
        
        assert keywords == ["关键词1", "关键词2", "关键词3"]
    
    def test_parse_keywords_response_comma_separated(self, mock_service):
        """测试解析逗号分隔的关键词响应"""
        comma_response = "关键词1, 关键词2, 关键词3"
        
        keywords = mock_service._parse_keywords_response(comma_response)
        
        assert keywords == ["关键词1", "关键词2", "关键词3"]
    
    def test_parse_keywords_response_fallback(self, mock_service):
        """测试关键词解析失败时的回退"""
        invalid_response = "这是一段普通文本"
        
        keywords = mock_service._parse_keywords_response(invalid_response)
        
        # 应该返回基于空格分割的关键词
        assert len(keywords) > 0
        assert all(len(kw) > 1 for kw in keywords)  # 关键词长度应大于1
    
    def test_load_model_configs(self, mock_service):
        """测试加载模型配置"""
        configs = mock_service._load_model_configs()
        
        # 验证配置结构
        assert "zhipu" in configs
        assert "xinghuo" in configs
        assert "wenxin" in configs
        assert "deepseek-v4-flash" in configs
        assert "deepseek-v4-pro" in configs
        assert "mock" in configs
        
        # 验证配置内容
        zhipu_config = configs["zhipu"]
        assert zhipu_config["name"] == "zhipu"
        assert zhipu_config["provider"] == "智谱AI"
        assert zhipu_config["model_name"] == "glm-4"
        assert zhipu_config["is_default"] == True
    
    def test_get_default_model(self, mock_service):
        """测试获取默认模型"""
        default_model = mock_service._get_default_model()
        
        # 应该返回有API密钥的模型或模拟模型
        assert default_model["name"] in ["deepseek-v4-flash", "deepseek-v4-pro", "zhipu", "xinghuo", "wenxin", "mock"]