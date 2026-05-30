#!/usr/bin/env python3
"""
AI智能组织服务简单演示脚本
展示AI服务的核心功能，避免编码问题
"""

import asyncio
import json
from sqlalchemy.orm import Session
from unittest.mock import Mock
from services.ai_service import AIService

async def demo_ai_service_simple():
    """演示AI智能组织服务的核心功能"""
    print("=" * 60)
    print("AI智能组织服务演示")
    print("=" * 60)
    
    # 创建模拟数据库会话
    mock_db = Mock(spec=Session)
    
    # 创建AI服务实例
    ai_service = AIService(mock_db)
    
    print("\n1. 获取可用AI模型")
    print("-" * 40)
    models = ai_service.get_available_models()
    for model in models:
        print(f"- {model['name']} ({model['provider']}): {model['description']}")
    
    print("\n2. 获取可用模板")
    print("-" * 40)
    templates = ai_service.get_available_templates()
    for template in templates:
        print(f"- {template['name']}: {template['description']}")
        print(f"  类别: {template['category']}, 字段: {', '.join(template['fields'])}")
    
    print("\n3. 演示关键词提取")
    print("-" * 40)
    test_text = """
    人工智能是计算机科学的一个分支，旨在创造能够执行通常需要人类智能的任务的机器。
    这些任务包括学习、推理、问题解决、感知和语言理解。
    机器学习是人工智能的一个子集，专注于通过算法让计算机从数据中学习。
    """
    
    print("输入文本:")
    print(test_text.strip())
    
    try:
        keywords = await ai_service.extract_keywords(
            text=test_text,
            max_keywords=5
        )
        print(f"\n提取的关键词: {', '.join(keywords)}")
    except Exception as e:
        print(f"关键词提取失败: {e}")
    
    print("\n4. 演示模拟流式笔记组织")
    print("-" * 40)
    
    # 模拟记录数据
    mock_records = [
        {
            "id": 1,
            "content": "今天学习了Python的面向对象编程，包括类、对象、继承和多态的概念。",
            "source_type": "text",
            "summary": "Python面向对象编程学习",
            "tags": ["Python", "编程", "面向对象"],
            "created_at": "2024-01-01T10:00:00"
        },
        {
            "id": 2,
            "content": "阅读了关于机器学习算法的文章，了解了监督学习和无监督学习的区别。",
            "source_type": "url",
            "summary": "机器学习算法学习",
            "tags": ["机器学习", "算法", "AI"],
            "created_at": "2024-01-02T14:30:00"
        }
    ]
    
    print("模拟记录数据:")
    for record in mock_records:
        print(f"- 记录{record['id']}: {record['summary']}")
    
    print("\n模拟流式组织过程:")
    
    # 使用模拟流式响应
    async def demo_stream_organization():
        async for chunk in ai_service._mock_stream_response("模拟组织提示词"):
            if chunk["type"] == "thinking":
                print(f"[思考] {chunk['content']}")
            elif chunk["type"] == "organizing":
                print(f"[组织] {chunk['content']}")
            elif chunk["type"] == "content":
                print(f"[内容] {chunk['content']}")
            elif chunk["type"] == "completed":
                print("[完成] 组织完成")
    
    await demo_stream_organization()
    
    print("\n5. 演示基于模板生成笔记")
    print("-" * 40)
    
    try:
        # 模拟模板生成
        mock_note = {
            "note_id": 1,
            "title": "周报总结",
            "content": "本周学习了Python面向对象编程和机器学习算法...",
            "template": "weekly_report",
            "generated_at": "2024-01-03T16:00:00"
        }
        
        print(f"模板: {mock_note['template']}")
        print(f"标题: {mock_note['title']}")
        print(f"内容预览: {mock_note['content'][:100]}...")
        
    except Exception as e:
        print(f"模板生成演示失败: {e}")
    
    print("\n6. 演示AI使用统计")
    print("-" * 40)
    
    try:
        stats = ai_service.get_ai_usage_stats(1)
        print(f"用户ID: {stats['user_id']}")
        print(f"AI生成笔记总数: {stats['total_ai_notes']}")
        print(f"使用的模型: {list(stats['models_used'].keys())}")
        print(f"使用的模板: {list(stats['templates_used'].keys())}")
        print(f"最近7天活动: {stats['recent_activity']} 次")
        
    except Exception as e:
        print(f"统计获取失败: {e}")
    
    print("\n7. API端点演示")
    print("-" * 40)
    
    api_endpoints = [
        ("POST", "/api/v1/ai/organize", "智能组织笔记"),
        ("POST", "/api/v1/ai/generate-from-template", "基于模板生成笔记"),
        ("POST", "/api/v1/ai/summarize", "总结记录内容"),
        ("POST", "/api/v1/ai/extract-keywords", "提取关键词"),
        ("GET", "/api/v1/ai/models", "获取可用模型"),
        ("GET", "/api/v1/ai/templates", "获取可用模板"),
        ("GET", "/api/v1/ai/usage-stats", "获取AI使用统计"),
        ("POST", "/api/v1/ai/test-connection", "测试AI连接"),
        ("GET", "/api/v1/ai/template-details/{template_name}", "获取模板详情"),
        ("POST", "/api/v1/ai/batch-organize", "批量组织笔记"),
        ("WS", "/api/v1/ws/ai/organize", "WebSocket流式组织")
    ]
    
    for method, endpoint, description in api_endpoints:
        print(f"{method:6} {endpoint:40} {description}")
    
    print("\n" + "=" * 60)
    print("AI智能组织服务演示完成")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(demo_ai_service_simple())