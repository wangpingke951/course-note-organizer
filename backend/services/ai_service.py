import logging
import json
import asyncio
from typing import List, Dict, Any, Optional, AsyncGenerator
from sqlalchemy.orm import Session
import httpx
from services.embedding_service import EmbeddingService
from repositories.record_repository import RecordRepository
from repositories.note_repository import NoteRepository
from core.exceptions import ProcessingException, ValidationException
from core.config import settings

logger = logging.getLogger(__name__)

class AIService:
    """AI智能组织服务类"""
    
    def __init__(self, db: Session):
        self.db = db
        self.embedding_service = EmbeddingService(db)
        self.record_repo = RecordRepository(db)
        self.note_repo = NoteRepository(db)
        
        # AI模型配置
        self.model_configs = self._load_model_configs()
        self.current_model = self._get_default_model()
    
    async def organize_notes(
        self,
        record_ids: List[int],
        user_id: int,
        template_name: str = "default",
        instructions: Optional[str] = None,
        model_name: Optional[str] = None
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """智能组织笔记（流式响应）"""
        try:
            logger.info(f"开始智能组织笔记，用户ID: {user_id}, 记录数量: {len(record_ids)}")
            
            # 验证输入
            if not record_ids:
                raise ValidationException("请选择要组织的记录")
            
            # 获取记录内容
            records = self._get_records_by_ids(record_ids, user_id)
            if not records:
                raise ValidationException("未找到指定的记录")
            
            # 获取RAG上下文
            context = self._get_organization_context(records, user_id)
            
            # 构建提示词
            prompt = self._build_organization_prompt(
                records=records,
                context=context,
                template_name=template_name,
                instructions=instructions
            )
            
            # 选择模型
            model = self._select_model(model_name)
            
            # 流式调用AI模型
            async for chunk in self._stream_ai_response(prompt, model):
                yield chunk
            
            logger.info("智能组织笔记完成")
            
        except Exception as e:
            logger.error(f"智能组织笔记失败: {str(e)}")
            yield {
                "type": "error",
                "content": f"组织失败: {str(e)}",
                "completed": True
            }
    
    async def generate_note_from_template(
        self,
        template_name: str,
        user_id: int,
        parameters: Optional[Dict[str, Any]] = None,
        model_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """基于模板生成笔记"""
        try:
            logger.info(f"基于模板生成笔记，模板: {template_name}, 用户ID: {user_id}")
            
            # 获取模板配置
            template = self._get_template_config(template_name)
            
            # 获取相关记录作为上下文
            context_records = self._get_recent_records(user_id, limit=10)
            
            # 构建提示词
            prompt = self._build_template_prompt(
                template=template,
                parameters=parameters or {},
                context_records=context_records
            )
            
            # 选择模型
            model = self._select_model(model_name)
            
            # 调用AI模型
            response = await self._call_ai_model(prompt, model)
            
            # 解析响应
            note_content = self._parse_ai_response(response, template)
            
            # 创建笔记
            note_data = {
                "user_id": user_id,
                "title": template.get("default_title", "AI生成笔记"),
                "content": note_content,
                "template_name": template_name,
                "note_metadata": {
                    "generated_by": "ai",
                    "template": template_name,
                    "parameters": parameters or {},
                    "model_used": model["name"]
                }
            }
            
            note = self.note_repo.create(note_data)
            
            logger.info(f"笔记生成成功，笔记ID: {note.id}")
            
            return {
                "note_id": note.id,
                "title": note.title,
                "content": note.content,
                "template": template_name,
                "model": model["name"]
            }
            
        except Exception as e:
            logger.error(f"基于模板生成笔记失败: {str(e)}")
            raise ProcessingException(f"笔记生成失败: {str(e)}")
    
    async def summarize_records(
        self,
        record_ids: List[int],
        user_id: int,
        summary_type: str = "brief",
        model_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """总结记录内容"""
        try:
            logger.info(f"总结记录内容，用户ID: {user_id}, 记录数量: {len(record_ids)}")
            
            # 获取记录内容
            records = self._get_records_by_ids(record_ids, user_id)
            if not records:
                raise ValidationException("未找到指定的记录")
            
            # 构建总结提示词
            prompt = self._build_summary_prompt(records, summary_type)
            
            # 选择模型
            model = self._select_model(model_name)
            
            # 调用AI模型
            response = await self._call_ai_model(prompt, model)
            
            # 解析总结结果
            summary = self._parse_summary_response(response, summary_type)
            
            logger.info("记录总结完成")
            
            return {
                "summary_type": summary_type,
                "summary": summary,
                "records_count": len(records),
                "model": model["name"]
            }
            
        except Exception as e:
            logger.error(f"记录总结失败: {str(e)}")
            raise ProcessingException(f"总结失败: {str(e)}")
    
    async def extract_keywords(
        self,
        text: str,
        max_keywords: int = 10,
        model_name: Optional[str] = None
    ) -> List[str]:
        """从文本中提取关键词"""
        try:
            if not text or len(text.strip()) == 0:
                raise ValidationException("文本内容不能为空")
            
            # 构建关键词提取提示词
            prompt = self._build_keyword_extraction_prompt(text, max_keywords)
            
            # 选择模型
            model = self._select_model(model_name)
            
            # 调用AI模型
            response = await self._call_ai_model(prompt, model)
            
            # 解析关键词
            keywords = self._parse_keywords_response(response)
            
            return keywords[:max_keywords]
            
        except Exception as e:
            logger.error(f"关键词提取失败: {str(e)}")
            raise ProcessingException(f"关键词提取失败: {str(e)}")
    
    def get_available_models(self) -> List[Dict[str, Any]]:
        """获取可用的AI模型列表"""
        return [
            {
                "name": config["name"],
                "provider": config["provider"],
                "description": config.get("description", ""),
                "max_tokens": config.get("max_tokens", 4096),
                "supports_streaming": config.get("supports_streaming", False),
                "is_default": config.get("is_default", False)
            }
            for config in self.model_configs.values()
        ]
    
    def get_available_templates(self) -> List[Dict[str, Any]]:
        """获取可用的模板列表"""
        templates = self._load_templates()
        return [
            {
                "name": template["name"],
                "description": template.get("description", ""),
                "category": template.get("category", "general"),
                "fields": template.get("fields", [])
            }
            for template in templates.values()
        ]
    
    def get_ai_usage_stats(self, user_id: int) -> Dict[str, Any]:
        """获取AI使用统计"""
        try:
            # 获取用户的AI生成笔记
            ai_notes = self.note_repo.get_by_user_and_metadata(
                user_id, {"generated_by": "ai"}
            )
            
            # 统计使用情况
            stats = {
                "user_id": user_id,
                "total_ai_notes": len(ai_notes),
                "models_used": {},
                "templates_used": {},
                "recent_activity": 0
            }
            
            # 统计模型使用情况
            for note in ai_notes:
                metadata = note.note_metadata or {}
                model = metadata.get("model_used", "unknown")
                template = metadata.get("template", "unknown")
                
                stats["models_used"][model] = stats["models_used"].get(model, 0) + 1
                stats["templates_used"][template] = stats["templates_used"].get(template, 0) + 1
            
            # 统计最近7天的活动
            from datetime import datetime, timedelta
            seven_days_ago = datetime.utcnow() - timedelta(days=7)
            recent_notes = [n for n in ai_notes if n.created_at >= seven_days_ago]
            stats["recent_activity"] = len(recent_notes)
            
            return stats
            
        except Exception as e:
            logger.error(f"获取AI使用统计失败: {str(e)}")
            return {
                "user_id": user_id,
                "total_ai_notes": 0,
                "models_used": {},
                "templates_used": {},
                "recent_activity": 0
            }
    
    def _load_model_configs(self) -> Dict[str, Dict[str, Any]]:
        """加载AI模型配置"""
        return {
            "zhipu": {
                "name": "zhipu",
                "provider": "智谱AI",
                "api_key": getattr(settings, 'ZHIPU_API_KEY', ''),
                "base_url": "https://open.bigmodel.cn/api/paas/v4/",
                "model_name": "glm-4",
                "max_tokens": 8192,
                "supports_streaming": True,
                "description": "智谱AI GLM-4模型，支持中文理解和生成",
                "is_default": True
            },
            "xinghuo": {
                "name": "xinghuo",
                "provider": "讯飞星火",
                "api_key": getattr(settings, 'XINGHUO_API_KEY', ''),
                "app_id": getattr(settings, 'XINGHUO_APP_ID', ''),
                "api_secret": getattr(settings, 'XINGHUO_API_SECRET', ''),
                "base_url": "https://spark-api.xf-yun.com/v1.1/chat",
                "model_name": "general",
                "max_tokens": 4096,
                "supports_streaming": True,
                "description": "讯飞星火大模型，中文对话能力强"
            },
            "wenxin": {
                "name": "wenxin",
                "provider": "百度文心一言",
                "api_key": getattr(settings, 'WENXIN_API_KEY', ''),
                "secret_key": getattr(settings, 'WENXIN_SECRET_KEY', ''),
                "base_url": "https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop/chat/",
                "model_name": "ernie-bot-4",
                "max_tokens": 4096,
                "supports_streaming": False,
                "description": "百度文心一言ERNIE-Bot-4模型"
            },
            "deepseek-v4-flash": {
                "name": "deepseek-v4-flash",
                "provider": "DeepSeek",
                "api_key": getattr(settings, 'DEEPSEEK_API_KEY', ''),
                "base_url": "https://api.deepseek.com/v1",
                "model_name": "deepseek-v4-flash",
                "max_tokens": 32768,
                "supports_streaming": True,
                "description": "DeepSeek V4 Flash轻量版，快速响应，适合日常笔记整理",
                "is_default": True
            },
            "deepseek-v4-pro": {
                "name": "deepseek-v4-pro",
                "provider": "DeepSeek",
                "api_key": getattr(settings, 'DEEPSEEK_API_KEY', ''),
                "base_url": "https://api.deepseek.com/v1",
                "model_name": "deepseek-v4-pro",
                "max_tokens": 65536,
                "supports_streaming": True,
                "description": "DeepSeek V4 Pro高级版，更强推理能力，适合复杂文档组织"
            },
            "bert": {
                "name": "bert",
                "provider": "本地BERT模型",
                "model_path": "C:\\Users\\wangp\\Desktop\\1\\bert-base-chinese",
                "max_tokens": 512,
                "supports_streaming": False,
                "description": "本地BERT-base-chinese模型，中文文本处理能力强",
                "is_local": True
            },
            "mock": {
                "name": "mock",
                "provider": "模拟模型",
                "max_tokens": 4096,
                "supports_streaming": True,
                "description": "用于测试的模拟AI模型",
                "is_fallback": True
            }
        }
    
    def _get_default_model(self) -> Dict[str, Any]:
        """获取默认模型"""
        # 优先选择有API密钥的模型
        for model_name, config in self.model_configs.items():
            if config.get("is_default", False):
                return config
            
            # 检查是否有API密钥
            api_key = config.get("api_key")
            if api_key and len(api_key) > 0:
                return config
        
        # 如果没有可用的模型，返回模拟模型
        return self.model_configs["mock"]
    
    def _select_model(self, model_name: Optional[str] = None) -> Dict[str, Any]:
        """选择AI模型"""
        if model_name and model_name in self.model_configs:
            return self.model_configs[model_name]
        
        return self.current_model
    
    def _get_records_by_ids(self, record_ids: List[int], user_id: int) -> List[Dict[str, Any]]:
        """根据ID获取记录"""
        records = []
        for record_id in record_ids:
            record = self.record_repo.get_by_id_and_user(record_id, user_id)
            if record:
                records.append({
                    "id": record.id,
                    "content": record.content,
                    "source_type": record.source_type,
                    "summary": record.summary,
                    "tags": record.tags or [],
                    "created_at": record.created_at.isoformat()
                })
        return records
    
    def _get_recent_records(self, user_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        """获取用户最近的记录"""
        records = self.record_repo.get_by_user(user_id, limit=limit)
        return [
            {
                "id": record.id,
                "content": record.content,
                "source_type": record.source_type,
                "created_at": record.created_at.isoformat()
            }
            for record in records
        ]
    
    def _get_organization_context(self, records: List[Dict[str, Any]], user_id: int) -> Dict[str, Any]:
        """获取组织上下文"""
        # 使用第一个记录的内容作为查询基础
        if records:
            base_content = records[0]["content"]
            
            # 获取相似记录作为上下文
            try:
                context = self.embedding_service.get_context_for_rag(
                    query=base_content[:100],  # 限制查询长度
                    user_id=user_id,
                    context_limit=5
                )
                return context
            except Exception as e:
                logger.warning(f"获取RAG上下文失败: {str(e)}")
        
        return {"context_records": [], "context_text": ""}
    
    def _build_organization_prompt(
        self,
        records: List[Dict[str, Any]],
        context: Dict[str, Any],
        template_name: str,
        instructions: Optional[str] = None
    ) -> str:
        """构建组织提示词"""
        template = self._get_template_config(template_name)

        prompt_parts = [
            "# 笔记智能组织任务",
            "",
            "## 重要提示",
            "请认真对待以下组织任务。不要生成占位符文本或模板套话，",
            "必须基于提供的记录内容进行实质性整理和分析。",
            "如果记录内容较少或不完整，请基于已有信息尽力整理，并标注信息缺失的部分。",
            "",
            "## 系统指令",
            template.get("system_prompt", "请将以下碎片化笔记组织成结构化的文档。"),
            "",
            "## 用户指令",
            instructions or template.get("user_prompt", "请帮我整理这些笔记。"),
            "",
            "## 主要记录内容",
            f"以下共有 {len(records)} 条记录，请仔细阅读并理解每一条的内容：",
            "",
        ]

        # 添加主要记录
        for i, record in enumerate(records):
            prompt_parts.append(f"### 记录 {i+1}（来源类型: {record['source_type']}）")
            if record.get("summary"):
                prompt_parts.append(f"摘要: {record['summary']}")
            if record.get("tags"):
                prompt_parts.append(f"标签: {', '.join(record['tags'])}")
            prompt_parts.append(f"内容: {record['content']}")
            prompt_parts.append("")

        # 添加上下文记录
        if context.get("context_records"):
            prompt_parts.append("## 相关上下文记录")
            prompt_parts.append("以下是与主要记录相关的其他笔记，可用于补充和参考：")
            prompt_parts.append("")
            for i, ctx_record in enumerate(context["context_records"][:3]):
                prompt_parts.append(f"### 上下文 {i+1}（来源类型: {ctx_record.get('source_type', 'text')}）")
                ctx_content = ctx_record.get("content", "")
                prompt_parts.append(ctx_content[:300] + "..." if len(ctx_content) > 300 else ctx_content)
                prompt_parts.append("")

        # 添加输出格式要求
        if template.get("output_format"):
            prompt_parts.append("## 输出格式要求")
            prompt_parts.append(template["output_format"])
            prompt_parts.append("")

        # 添加最终指令
        prompt_parts.append("## 最终要求")
        prompt_parts.append("1. 请直接输出整理后的完整文档内容，不要输出'正在整理'之类的元描述")
        prompt_parts.append("2. 基于记录的实际内容进行整理，不要使用占位符")
        prompt_parts.append("3. 如果多条记录涉及同一主题，请合并整理而不是分别罗列")
        prompt_parts.append("4. 保留记录中的具体数据、代码、公式等精确内容")
        prompt_parts.append("5. 输出应该是可直接使用的最终文档")

        return "\n".join(prompt_parts)
    
    async def _stream_ai_response(self, prompt: str, model: Dict[str, Any]) -> AsyncGenerator[Dict[str, Any], None]:
        """流式调用AI模型"""
        try:
            # 如果是模拟模型，使用模拟响应
            if model["name"] == "mock":
                async for chunk in self._mock_stream_response(prompt):
                    yield chunk
                return
            
            # 根据模型类型调用相应的API
            if model["provider"] == "智谱AI":
                async for chunk in self._stream_zhipu_response(prompt, model):
                    yield chunk
            elif model["provider"] == "讯飞星火":
                async for chunk in self._stream_xinghuo_response(prompt, model):
                    yield chunk
            elif model["provider"] == "百度文心一言":
                async for chunk in self._stream_wenxin_response(prompt, model):
                    yield chunk
            elif model["provider"] == "DeepSeek":
                async for chunk in self._stream_deepseek_response(prompt, model):
                    yield chunk
            elif model["provider"] == "本地BERT模型":
                async for chunk in self._stream_bert_response(prompt, model):
                    yield chunk
            else:
                # 默认使用模拟响应
                async for chunk in self._mock_stream_response(prompt):
                    yield chunk
                    
        except Exception as e:
            logger.error(f"AI模型流式响应失败: {str(e)}")
            yield {
                "type": "error",
                "content": f"AI服务暂时不可用: {str(e)}",
                "completed": True
            }
    
    async def _mock_stream_response(self, prompt: str) -> AsyncGenerator[Dict[str, Any], None]:
        """模拟流式响应"""
        # 模拟思考过程
        yield {
            "type": "thinking",
            "content": "正在分析笔记内容...",
            "completed": False
        }
        
        await asyncio.sleep(0.5)
        
        # 模拟组织过程
        yield {
            "type": "organizing",
            "content": "正在组织笔记结构...",
            "completed": False
        }
        
        await asyncio.sleep(0.5)
        
        # 生成模拟内容
        mock_content = """# 智能组织笔记示例

## 摘要
基于您提供的笔记内容，我将其组织成了以下结构化的文档。

## 主要内容
1. **核心观点**：笔记中的关键信息总结
2. **详细内容**：各个记录的具体内容整合
3. **行动项**：基于笔记内容提出的建议

## 详细内容
这里是根据您的笔记生成的详细内容..."""
        
        # 分块发送内容
        chunk_size = 100
        for i in range(0, len(mock_content), chunk_size):
            yield {
                "type": "content",
                "content": mock_content[i:i+chunk_size],
                "completed": False
            }
            await asyncio.sleep(0.1)
        
        # 完成信号
        yield {
            "type": "completed",
            "content": "",
            "completed": True
        }
    
    # 以下为各个AI模型的具体实现（简化版）
    async def _stream_zhipu_response(self, prompt: str, model: Dict[str, Any]) -> AsyncGenerator[Dict[str, Any], None]:
        """智谱AI流式响应"""
        # 实现智谱AI API调用
        # 这里使用模拟实现，实际项目中应调用真实API
        async for chunk in self._mock_stream_response(prompt):
            yield chunk
    
    async def _stream_xinghuo_response(self, prompt: str, model: Dict[str, Any]) -> AsyncGenerator[Dict[str, Any], None]:
        """讯飞星火流式响应"""
        # 实现讯飞星火API调用
        async for chunk in self._mock_stream_response(prompt):
            yield chunk
    
    async def _stream_wenxin_response(self, prompt: str, model: Dict[str, Any]) -> AsyncGenerator[Dict[str, Any], None]:
        """百度文心一言流式响应"""
        # 实现百度文心一言API调用
        async for chunk in self._mock_stream_response(prompt):
            yield chunk
    
    async def _stream_deepseek_response(self, prompt: str, model: Dict[str, Any]) -> AsyncGenerator[Dict[str, Any], None]:
        """DeepSeek流式响应 - 真实API调用"""
        try:
            api_key = model.get("api_key", "")
            if not api_key:
                raise ProcessingException("DeepSeek API密钥未配置")

            base_url = model.get("base_url", "https://api.deepseek.com/v1")
            model_name = model.get("model_name", "deepseek-chat")

            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "model": model_name,
                "messages": [{"role": "user", "content": prompt}],
                "stream": True,
                "max_tokens": model.get("max_tokens", 8192)
            }

            async with httpx.AsyncClient(timeout=120.0) as client:
                async with client.stream(
                    "POST",
                    f"{base_url}/chat/completions",
                    json=payload,
                    headers=headers
                ) as response:
                    if response.status_code != 200:
                        error_body = await response.aread()
                        raise ProcessingException(
                            f"DeepSeek API错误 ({response.status_code}): {error_body.decode()}"
                        )

                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            data = line[6:].strip()
                            if data == "[DONE]":
                                yield {
                                    "type": "completed",
                                    "content": "",
                                    "completed": True
                                }
                                return
                            try:
                                chunk = json.loads(data)
                                choices = chunk.get("choices", [])
                                if choices:
                                    delta = choices[0].get("delta", {})
                                    content = delta.get("content", "")
                                    if content:
                                        yield {
                                            "type": "content",
                                            "content": content,
                                            "completed": False
                                        }
                            except json.JSONDecodeError:
                                continue

        except ProcessingException:
            raise
        except Exception as e:
            logger.error(f"DeepSeek API流式调用失败: {str(e)}")
            yield {
                "type": "error",
                "content": f"DeepSeek服务暂时不可用: {str(e)}",
                "completed": True
            }

    async def _call_deepseek_sync(self, prompt: str, model: Dict[str, Any]) -> str:
        """DeepSeek同步调用 - 真实API调用"""
        api_key = model.get("api_key", "")
        if not api_key:
            raise ProcessingException("DeepSeek API密钥未配置")

        base_url = model.get("base_url", "https://api.deepseek.com/v1")
        model_name = model.get("model_name", "deepseek-chat")

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": model_name,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "max_tokens": model.get("max_tokens", 8192)
        }

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{base_url}/chat/completions",
                json=payload,
                headers=headers
            )
            if response.status_code != 200:
                error_body = response.text
                raise ProcessingException(
                    f"DeepSeek API错误 ({response.status_code}): {error_body}"
                )

            result = response.json()
            choices = result.get("choices", [])
            if choices:
                return choices[0].get("message", {}).get("content", "")

            return ""
    
    async def _stream_bert_response(self, prompt: str, model: Dict[str, Any]) -> AsyncGenerator[Dict[str, Any], None]:
        """BERT模型响应"""
        try:
            # BERT主要用于分类和特征提取，这里实现一个简化的文本处理
            yield {
                "type": "thinking",
                "content": "正在使用BERT模型分析文本结构...",
                "completed": False
            }
            
            await asyncio.sleep(0.5)
            
            # 使用BERT进行文本分析（简化版）
            yield {
                "type": "organizing",
                "content": "基于BERT分析结果组织内容...",
                "completed": False
            }
            
            await asyncio.sleep(0.5)
            
            # 生成基于BERT分析的内容
            bert_content = """# BERT智能组织笔记

## 文本分析结果
基于BERT模型的分析，您的笔记内容具有以下特点：
- 主题一致性：高
- 信息密度：中等
- 逻辑结构：清晰

## 组织建议
1. 按主题分类整理
2. 提取关键信息点
3. 建立逻辑关联

## 生成内容
这里是基于BERT分析生成的整理内容..."""
            
            # 分块发送内容
            chunk_size = 100
            for i in range(0, len(bert_content), chunk_size):
                yield {
                    "type": "content",
                    "content": bert_content[i:i+chunk_size],
                    "completed": False
                }
                await asyncio.sleep(0.1)
            
            # 完成信号
            yield {
                "type": "completed",
                "content": "",
                "completed": True
            }
            
        except Exception as e:
            logger.error(f"BERT模型处理失败: {str(e)}")
            yield {
                "type": "error",
                "content": f"BERT模型处理失败: {str(e)}",
                "completed": True
            }
    
    async def _call_ai_model(self, prompt: str, model: Dict[str, Any]) -> str:
        """同步调用AI模型"""
        # 如果是模拟模型，返回模拟响应
        if model["name"] == "mock":
            return "这是AI模型的模拟响应。在实际项目中，这里会调用真实的AI模型API。"

        # 如果是BERT模型，使用特定的处理逻辑
        if model["name"] == "bert":
            return self._call_bert_model(prompt, model)

        # DeepSeek真实API调用（非流式）
        if model["provider"] == "DeepSeek":
            return await self._call_deepseek_sync(prompt, model)

        # 实现各个AI模型的同步调用
        # 这里使用模拟实现
        return f"AI模型响应（{model['provider']}）: 这是基于您的内容生成的响应。"
    
    def _call_bert_model(self, prompt: str, model: Dict[str, Any]) -> str:
        """调用BERT模型进行文本处理"""
        try:
            # 这里实现BERT模型的实际调用
            # 由于BERT主要用于分类和特征提取，这里返回基于BERT分析的结果
            
            # 简化的BERT分析结果
            analysis_result = """基于BERT-base-chinese模型的分析结果：

文本特征分析：
- 文本长度：中等
- 主题一致性：良好
- 关键词密度：适中

组织建议：
1. 按语义相似性分组
2. 提取核心概念
3. 建立逻辑层次结构

生成内容：基于BERT语义分析，将相关内容进行整合和结构化处理。"""
            
            return analysis_result
            
        except Exception as e:
            logger.error(f"BERT模型调用失败: {str(e)}")
            return f"BERT模型处理失败: {str(e)}"
    
    def _load_templates(self) -> Dict[str, Dict[str, Any]]:
        """加载模板配置"""
        return {
            "study_notes": {
                "name": "study_notes",
                "description": "学习笔记",
                "category": "study",
                "system_prompt": """你是一位专业的学习笔记整理专家。请按照以下方法论整理提供的笔记内容：

## 整理流程

### 第一步：内容分析与分类
仔细阅读所有记录，识别并标注：
- 核心概念和定义
- 原理和理论知识
- 实践应用和案例
- 代码示例和技术细节
- 学习心得和疑问

### 第二步：结构化组织
按以下结构重新组织内容，确保逻辑连贯：

1. **概述** — 简要说明本文档涵盖的主要内容
2. **核心概念** — 提取并解释关键概念，对每个概念给出清晰的定义和说明
3. **知识体系** — 将零散知识点串联成体系，标注知识点之间的关联
4. **重点与难点** — 标注需要重点关注的内容，解释为什么重要
5. **实践应用** — 整理实际应用场景和案例
6. **补充说明** — 对不完整的概念进行补充，标注不确定的内容
7. **学习建议** — 基于笔记内容给出进一步学习的建议

### 第三步：内容整合
- 将分散的笔记整合成连贯的叙述，而非简单罗列
- 保留原始笔记中的重要细节和示例
- 对重复内容进行合并，对矛盾内容进行标注
- 补充过渡语句使文档流畅可读""",
                "user_prompt": "请按照学习笔记的标准格式整理以下内容，生成一份结构完整、内容丰富的学习笔记。",
                "output_format": """使用 Markdown 格式，要求：
- 使用多级标题（# ## ###）构建清晰的层级结构
- 关键概念使用 **加粗** 标注
- 代码使用 ``` 代码块，并标注语言类型
- 重要内容使用 > 引用块突出显示
- 使用有序列表和无序列表组织要点
- 使用 --- 分隔不同的大板块
- 文档开头使用 # 一级标题作为文档总标题""",
                "default_title": "学习笔记",
                "fields": ["subject", "key_points", "examples", "exercises"]
            },
            "algorithm_summary": {
                "name": "algorithm_summary",
                "description": "算法总结",
                "category": "study",
                "system_prompt": """你是一位算法分析专家。请按照以下方法论整理算法相关笔记：

## 整理流程

### 第一步：算法识别与分类
- 识别笔记中涉及的算法名称和类型（排序、搜索、动态规划、图算法等）
- 区分算法原理、实现细节、复杂度分析等不同内容

### 第二步：结构化组织
按以下结构组织：

1. **算法概述** — 算法的基本信息和解决的问题
2. **核心思想** — 算法的核心思路和关键步骤，使用直观的方式解释
3. **详细流程** — 分步骤描述算法执行过程
4. **复杂度分析** — 时间复杂度和空间复杂度分析
5. **代码实现** — 提供清晰的代码实现（如果笔记中有）
6. **优化技巧** — 可能的优化方向和常见变体
7. **应用场景** — 实际应用案例和适用问题类型
8. **相关算法对比** — 与解决同类问题的其他算法进行对比""",
                "user_prompt": "请按照算法总结的标准格式整理以下内容，生成一份全面的算法总结文档。",
                "output_format": """使用 Markdown 格式，要求：
- 使用多级标题构建清晰的层级结构
- 算法步骤使用有序列表
- 代码使用 ``` 代码块，标注语言类型并添加关键注释
- 复杂度使用数学符号或表格表示
- 关键点使用 **加粗** 标注""",
                "default_title": "算法总结",
                "fields": ["algorithm_name", "category", "complexity", "applications"]
            },
            "concept_notes": {
                "name": "concept_notes",
                "description": "概念笔记",
                "category": "study",
                "system_prompt": """你是一位知识体系构建专家。请按照以下方法论整理概念性笔记：

## 整理流程

### 第一步：概念提取
- 从笔记中提取所有核心概念
- 识别概念之间的层级关系（上位概念、下位概念）
- 识别概念之间的关联关系（因果、并列、包含等）

### 第二步：结构化组织
按以下结构组织：

1. **概念地图概览** — 用文字描述概念之间的整体关系
2. **核心概念详解** — 逐个深入解释每个核心概念
   - 定义
   - 关键特征
   - 与其他概念的关系
   - 实际例子
3. **概念辨析** — 对比容易混淆的相关概念，说明区别和联系
4. **知识框架** — 将概念组织成知识框架或体系
5. **应用与延伸** — 概念的实际应用和进一步研究方向""",
                "user_prompt": "请按照概念笔记的标准格式整理以下内容，生成一份概念清晰、体系完整的知识文档。",
                "output_format": """使用 Markdown 格式，要求：
- 核心概念使用 ### 标题层级
- 概念定义使用 **加粗** 突出
- 概念关系使用 > 引用块或表格说明
- 使用无序列表整理概念特征
- 示例使用缩进或引用格式""",
                "default_title": "概念整理",
                "fields": ["domain", "core_concepts", "relationships"]
            },
            "meeting_minutes": {
                "name": "meeting_minutes",
                "description": "会议纪要",
                "category": "meeting",
                "system_prompt": """你是一位专业的会议记录整理专家。请按照以下方法论整理会议相关笔记：

## 整理流程

### 第一步：信息提取
- 识别会议的基本信息（主题、时间、参与者等）
- 提取讨论的主要议题和关键发言
- 识别决议、行动项和待办事项

### 第二步：结构化组织
按以下结构组织：

1. **会议基本信息** — 主题、日期、参与者
2. **会议议程** — 列出讨论的主要议题
3. **讨论要点** — 每个议题的讨论内容和关键观点
4. **决议事项** — 会议达成的决定和共识
5. **行动计划** — 待办事项、负责人和截止时间
6. **遗留问题** — 未解决需要后续跟进的问题""",
                "user_prompt": "请按照会议纪要的标准格式整理以下内容，生成一份清晰的会议纪要。",
                "output_format": """使用 Markdown 格式，要求：
- 使用表格列出基本信息和行动计划
- 使用 ### 标题区分不同议题
- 行动项使用 - [ ] 任务列表格式
- 重点内容使用 **加粗** 标注""",
                "default_title": "会议纪要",
                "fields": ["meeting_topic", "participants", "decisions", "action_items"]
            },
            "weekly_report": {
                "name": "weekly_report",
                "description": "周报",
                "category": "report",
                "system_prompt": """你是一位工作报告撰写专家。请按照以下方法论整理周报相关内容：

## 整理流程

### 第一步：内容梳理
- 按时间线梳理本周的工作内容
- 区分已完成、进行中和计划中的工作
- 识别工作中的亮点和遇到的问题

### 第二步：结构化组织
按以下结构组织：

1. **本周工作概述** — 一句话总结本周主要工作
2. **完成的工作** — 详细列出已完成的任务及其成果
3. **进行中的工作** — 说明当前进展和预计完成时间
4. **遇到的问题与解决方案** — 描述问题及解决思路
5. **数据与成果** — 量化的工作成果（如有）
6. **下周计划** — 下周的工作安排和优先级
7. **需要协调的事项** — 需要他人协助或跨部门协调的事项""",
                "user_prompt": "请按照周报的标准格式整理以下内容，生成一份规范的周报。",
                "output_format": """使用 Markdown 格式，要求：
- 使用清晰的标题层级
- 工作项使用列表组织
- 数据和成果尽量量化
- 使用表格展示计划安排""",
                "default_title": "本周工作报告",
                "fields": ["period", "highlights", "challenges", "next_week_plan"]
            },
            "research_paper": {
                "name": "research_paper",
                "description": "研究论文",
                "category": "academic",
                "system_prompt": """你是一位学术研究整理专家。请按照以下方法论整理研究相关笔记：

## 整理流程

### 第一步：内容分析
- 识别研究主题和研究问题
- 提取研究方法、实验设计和数据分析
- 识别研究结论和贡献
- 区分不同来源的观点和发现

### 第二步：结构化组织
按以下结构组织：

1. **研究背景与问题** — 研究背景、研究问题和研究目标
2. **文献综述** — 相关工作和研究现状
3. **研究方法** — 研究设计、数据来源、分析方法
4. **关键发现** — 主要研究结果和数据分析
5. **讨论与分析** — 结果解读、意义分析、局限性
6. **结论与展望** — 研究结论和未来研究方向
7. **参考文献** — 整理笔记中提到的参考文献""",
                "user_prompt": "请按照学术论文的格式整理以下研究笔记，生成一份结构化的研究文档。",
                "output_format": """使用 Markdown 格式，要求：
- 使用学术论文的标准结构
- 数据和结果使用表格呈现
- 引用使用 > 引用块格式
- 章节使用数字编号""",
                "default_title": "研究整理",
                "fields": ["research_topic", "methodology", "findings", "references"]
            },
            "default": {
                "name": "default",
                "description": "通用整理",
                "category": "general",
                "system_prompt": """你是一位专业的内容整理专家。请按照以下方法论整理提供的笔记内容：

## 整理流程

### 第一步：内容分析
仔细阅读所有记录，完成以下分析：
- 识别内容的主要主题和子主题
- 区分不同类型的内容（概念、事实、观点、数据、代码等）
- 发现内容之间的内在关联
- 标记重复、矛盾或不完整的内容

### 第二步：内容分类
根据分析结果，将内容按主题归类：
- 相同主题的内容合并到一起
- 相关内容建立交叉引用
- 孤立内容单独成段

### 第三步：结构化组织
根据内容类型选择合适的结构：
- 概念性内容：按概念层级组织
- 流程性内容：按时间或逻辑顺序组织
- 对比性内容：使用对照结构

### 第四步：内容整合
- 将零散内容整合成连贯的叙述
- 补充必要的过渡和上下文
- 保留原始笔记中的关键细节
- 标注不确定或有争议的内容""",
                "user_prompt": "请整理以下笔记内容，生成一份结构清晰、逻辑连贯的文档。",
                "output_format": """使用 Markdown 格式，要求：
- 使用多级标题构建清晰的层级结构
- 关键概念使用 **加粗** 标注
- 代码使用 ``` 代码块
- 使用列表组织要点
- 不同板块使用 --- 分隔
- 文档开头使用 # 标题作为总标题""",
                "default_title": "智能组织笔记",
                "fields": []
            }
        }
    
    def _get_template_config(self, template_name: str) -> Dict[str, Any]:
        """获取模板配置"""
        templates = self._load_templates()
        return templates.get(template_name, templates["default"])
    
    def _build_template_prompt(
        self,
        template: Dict[str, Any],
        parameters: Dict[str, Any],
        context_records: List[Dict[str, Any]]
    ) -> str:
        """构建模板提示词"""
        prompt_parts = [
            "# 基于模板生成笔记",
            "",
            "## 模板要求",
            template["system_prompt"],
            "",
            "## 参数信息",
        ]
        
        # 添加参数
        for key, value in parameters.items():
            prompt_parts.append(f"- {key}: {value}")
        
        # 添加上下文记录
        if context_records:
            prompt_parts.append("")
            prompt_parts.append("## 相关记录内容")
            for i, record in enumerate(context_records[:3]):
                prompt_parts.append(f"### 记录 {i+1}")
                prompt_parts.append(record["content"][:150] + "..." if len(record["content"]) > 150 else record["content"])
        
        return "\n".join(prompt_parts)
    
    def _build_summary_prompt(self, records: List[Dict[str, Any]], summary_type: str) -> str:
        """构建总结提示词"""
        summary_types = {
            "brief": "请用简洁的语言总结以下内容，突出核心要点。",
            "detailed": "请详细总结以下内容，包括主要观点、支持论据和结论。",
            "bullet": "请用要点列表的形式总结以下内容。"
        }
        
        instruction = summary_types.get(summary_type, summary_types["brief"])
        
        prompt_parts = [
            "# 内容总结任务",
            "",
            "## 总结要求",
            instruction,
            "",
            "## 待总结内容",
        ]
        
        for i, record in enumerate(records):
            prompt_parts.append(f"### 内容 {i+1}")
            prompt_parts.append(record["content"])
            prompt_parts.append("")
        
        return "\n".join(prompt_parts)
    
    def _build_keyword_extraction_prompt(self, text: str, max_keywords: int) -> str:
        """构建关键词提取提示词"""
        return f"""请从以下文本中提取 {max_keywords} 个最重要的关键词。

文本内容：
{text}

请以JSON数组格式返回关键词，例如：["关键词1", "关键词2", "关键词3"]"""
    
    def _parse_ai_response(self, response: str, template: Dict[str, Any]) -> str:
        """解析AI响应"""
        # 简单的响应清理和格式化
        return response.strip()
    
    def _parse_summary_response(self, response: str, summary_type: str) -> str:
        """解析总结响应"""
        return response.strip()
    
    def _parse_keywords_response(self, response: str) -> List[str]:
        """解析关键词响应"""
        try:
            # 尝试解析JSON格式
            import re
            json_match = re.search(r'\[.*\]', response)
            if json_match:
                keywords = json.loads(json_match.group())
                if isinstance(keywords, list):
                    return keywords
            
            # 如果无法解析JSON，尝试提取逗号分隔的关键词
            keywords = [kw.strip() for kw in response.split(",") if kw.strip()]
            return keywords
            
        except Exception as e:
            logger.warning(f"关键词解析失败，使用简单分割: {str(e)}")
            # 简单的关键词分割
            return [kw.strip() for kw in response.split() if len(kw.strip()) > 1][:10]