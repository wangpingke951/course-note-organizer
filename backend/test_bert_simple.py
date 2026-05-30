#!/usr/bin/env python3
"""
简单测试BERT模型集成
验证BERT-base-chinese模型是否能够正常集成到AI智能组织服务中
"""

import asyncio
from sqlalchemy.orm import Session
from unittest.mock import Mock
from services.ai_service import AIService

async def test_bert_model_simple():
    """简单测试BERT模型集成"""
    print("=" * 60)
    print("BERT模型集成测试")
    print("=" * 60)
    
    # 创建模拟数据库会话
    mock_db = Mock(spec=Session)
    
    # 创建AI服务实例
    ai_service = AIService(mock_db)
    
    print("\n1. 检查模型配置")
    print("-" * 40)
    
    # 获取可用模型
    models = ai_service.get_available_models()
    bert_model = None
    
    for model in models:
        print(f"- {model['name']} ({model['provider']}): {model['description']}")
        if model['name'] == 'bert':
            bert_model = model
    
    if bert_model:
        print(f"\n[成功] 成功检测到BERT模型配置")
        print(f"   模型路径: {bert_model.get('model_path', '未设置')}")
        print(f"   最大token数: {bert_model.get('max_tokens', '未设置')}")
        print(f"   支持流式: {bert_model.get('supports_streaming', False)}")
        print(f"   本地模型: {bert_model.get('is_local', False)}")
    else:
        print("[失败] 未找到BERT模型配置")
        return
    
    print("\n2. 测试BERT模型调用")
    print("-" * 40)
    
    # 测试同步调用
    try:
        test_prompt = "请帮我整理以下关于人工智能的学习笔记"
        result = await ai_service._call_ai_model(test_prompt, bert_model)
        print(f"[成功] BERT模型同步调用成功")
        print(f"   输入提示: {test_prompt}")
        print(f"   响应内容: {result[:200]}...")
    except Exception as e:
        print(f"[失败] BERT模型同步调用失败: {e}")
    
    print("\n3. 测试BERT模型流式响应")
    print("-" * 40)
    
    # 测试流式调用
    try:
        test_prompt = "请帮我整理以下关于机器学习的学习笔记"
        print(f"   输入提示: {test_prompt}")
        print("   流式响应过程:")
        
        chunk_count = 0
        async for chunk in ai_service._stream_bert_response(test_prompt, bert_model):
            chunk_count += 1
            if chunk["type"] == "thinking":
                print(f"   [思考] {chunk['content']}")
            elif chunk["type"] == "organizing":
                print(f"   [组织] {chunk['content']}")
            elif chunk["type"] == "content":
                print(f"   [内容] {chunk['content'][:50]}...")
            elif chunk["type"] == "completed":
                print(f"   [完成] {chunk['content']}")
            elif chunk["type"] == "error":
                print(f"   [错误] {chunk['content']}")
        
        print(f"[成功] BERT模型流式响应完成，共收到 {chunk_count} 个数据块")
        
    except Exception as e:
        print(f"[失败] BERT模型流式响应失败: {e}")
    
    print("\n4. 测试完整的笔记组织流程")
    print("-" * 40)
    
    # 模拟记录数据
    mock_records = [
        {
            "id": 1,
            "content": "今天学习了BERT模型的基本原理，包括Transformer架构和预训练方法。",
            "source_type": "text",
            "summary": "BERT模型学习",
            "tags": ["BERT", "深度学习", "NLP"],
            "created_at": "2024-01-01T10:00:00"
        },
        {
            "id": 2,
            "content": "BERT模型在中文文本处理方面表现出色，特别适合中文的自然语言理解任务。",
            "source_type": "url",
            "summary": "BERT中文处理",
            "tags": ["BERT", "中文", "NLP"],
            "created_at": "2024-01-02T14:30:00"
        }
    ]
    
    try:
        print("   模拟记录数据:")
        for record in mock_records:
            print(f"   - 记录{record['id']}: {record['summary']}")
        
        # 构建提示词
        prompt = ai_service._build_organization_prompt(
            records=mock_records,
            context={"context_records": [], "context_text": ""},
            template_name="default",
            instructions="请使用BERT模型进行智能组织"
        )
        
        print(f"   提示词长度: {len(prompt)} 字符")
        print(f"   提示词预览: {prompt[:100]}...")
        
        # 测试完整的组织流程
        print("\n   开始完整组织流程测试...")
        
        chunk_count = 0
        async for chunk in ai_service._stream_ai_response(prompt, bert_model):
            chunk_count += 1
            if chunk["type"] == "thinking":
                print(f"   [思考] {chunk['content']}")
            elif chunk["type"] == "organizing":
                print(f"   [组织] {chunk['content']}")
            elif chunk["type"] == "content":
                print(f"   [内容] {chunk['content'][:50]}...")
            elif chunk["type"] == "completed":
                print(f"   [完成] {chunk['content']}")
            elif chunk["type"] == "error":
                print(f"   [错误] {chunk['content']}")
        
        print(f"[成功] 完整组织流程测试完成，共收到 {chunk_count} 个数据块")
        
    except Exception as e:
        print(f"[失败] 完整组织流程测试失败: {e}")
    
    print("\n5. 测试关键词提取")
    print("-" * 40)
    
    try:
        test_text = """
        BERT（Bidirectional Encoder Representations from Transformers）是一种基于Transformer架构的预训练语言模型。
        它通过双向上下文理解来学习文本表示，在自然语言处理任务中表现出色。
        """
        
        keywords = await ai_service.extract_keywords(
            text=test_text,
            max_keywords=5,
            model_name="bert"
        )
        
        print(f"[成功] BERT关键词提取成功")
        print(f"   输入文本: {test_text.strip()}")
        print(f"   提取关键词: {', '.join(keywords)}")
        
    except Exception as e:
        print(f"[失败] BERT关键词提取失败: {e}")
    
    print("\n" + "=" * 60)
    print("BERT模型集成测试完成")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_bert_model_simple())