#!/usr/bin/env python3
"""
测试DeepSeek API密钥
验证DeepSeek API密钥是否能够正常调用AI智能组织服务
"""

import asyncio
import os
import sys
from sqlalchemy.orm import Session
from unittest.mock import Mock
from services.ai_service import AIService

# 设置DeepSeek API密钥
os.environ['DEEPSEEK_API_KEY'] = 'sk-766fdc224e7f4e24b683f018fec08407'

async def test_deepseek_api():
    """测试DeepSeek API密钥"""
    print("=" * 60)
    print("DeepSeek API密钥测试")
    print("=" * 60)
    
    # 创建模拟数据库会话
    mock_db = Mock(spec=Session)
    
    # 创建AI服务实例
    ai_service = AIService(mock_db)
    
    print("\n1. 检查模型配置")
    print("-" * 40)
    
    # 获取可用模型
    models = ai_service.get_available_models()
    deepseek_model = None
    
    for model in models:
        print(f"- {model['name']} ({model['provider']}): {model['description']}")
        if model['name'] == 'deepseek':
            deepseek_model = model
            print(f"  API密钥: {'已设置' if model.get('api_key') else '未设置'}")
    
    if deepseek_model:
        print(f"\n[成功] 成功检测到DeepSeek模型配置")
        print(f"   模型名称: {deepseek_model.get('model_name', '未设置')}")
        print(f"   API密钥: {'已设置' if deepseek_model.get('api_key') else '未设置'}")
        print(f"   基础URL: {deepseek_model.get('base_url', '未设置')}")
        print(f"   最大token数: {deepseek_model.get('max_tokens', '未设置')}")
        print(f"   支持流式: {deepseek_model.get('supports_streaming', False)}")
    else:
        print("[失败] 未找到DeepSeek模型配置")
        return
    
    print("\n2. 测试DeepSeek模型调用")
    print("-" * 40)
    
    # 测试同步调用
    try:
        test_prompt = "请帮我整理以下关于人工智能的学习笔记"
        result = await ai_service._call_ai_model(test_prompt, deepseek_model)
        print(f"[成功] DeepSeek模型同步调用成功")
        print(f"   输入提示: {test_prompt}")
        print(f"   响应内容: {result[:200]}...")
    except Exception as e:
        print(f"[失败] DeepSeek模型同步调用失败: {e}")
    
    print("\n3. 测试DeepSeek模型流式响应")
    print("-" * 40)
    
    # 测试流式调用
    try:
        test_prompt = "请帮我整理以下关于机器学习的学习笔记"
        print(f"   输入提示: {test_prompt}")
        print("   流式响应过程:")
        
        chunk_count = 0
        async for chunk in ai_service._stream_deepseek_response(test_prompt, deepseek_model):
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
        
        print(f"[成功] DeepSeek模型流式响应完成，共收到 {chunk_count} 个数据块")
        
    except Exception as e:
        print(f"[失败] DeepSeek模型流式响应失败: {e}")
    
    print("\n4. 测试完整的笔记组织流程")
    print("-" * 40)
    
    # 模拟记录数据
    mock_records = [
        {
            "id": 1,
            "content": "今天学习了深度学习的基本原理，包括神经网络和反向传播算法。",
            "source_type": "text",
            "summary": "深度学习学习",
            "tags": ["深度学习", "神经网络", "AI"],
            "created_at": "2024-01-01T10:00:00"
        },
        {
            "id": 2,
            "content": "深度学习在图像识别、自然语言处理等领域有广泛应用。",
            "source_type": "url",
            "summary": "深度学习应用",
            "tags": ["深度学习", "应用", "AI"],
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
            instructions="请使用DeepSeek模型进行智能组织"
        )
        
        print(f"   提示词长度: {len(prompt)} 字符")
        print(f"   提示词预览: {prompt[:100]}...")
        
        # 测试完整的组织流程
        print("\n   开始完整组织流程测试...")
        
        chunk_count = 0
        async for chunk in ai_service._stream_ai_response(prompt, deepseek_model):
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
    
    print("\n5. 测试API连接状态")
    print("-" * 40)
    
    try:
        # 测试API连接
        import httpx
        
        headers = {
            "Authorization": f"Bearer {os.environ['DEEPSEEK_API_KEY']}",
            "Content-Type": "application/json"
        }
        
        # 简单的API测试
        test_data = {
            "model": "deepseek-chat",
            "messages": [
                {"role": "user", "content": "你好，请回复'测试成功'"}
            ],
            "max_tokens": 50
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.deepseek.com/v1/chat/completions",
                headers=headers,
                json=test_data,
                timeout=30.0
            )
            
            if response.status_code == 200:
                result = response.json()
                content = result['choices'][0]['message']['content']
                print(f"[成功] DeepSeek API连接测试成功")
                print(f"   响应状态: {response.status_code}")
                print(f"   响应内容: {content}")
            else:
                print(f"[失败] DeepSeek API连接测试失败")
                print(f"   响应状态: {response.status_code}")
                print(f"   错误信息: {response.text}")
                
    except Exception as e:
        print(f"[失败] DeepSeek API连接测试异常: {e}")
    
    print("\n6. 测试关键词提取")
    print("-" * 40)
    
    try:
        test_text = """
        DeepSeek是一个专注于AI大模型研发的公司，提供高质量的对话模型服务。
        他们的模型在中文理解和生成方面表现出色，支持长文本处理。
        """
        
        keywords = await ai_service.extract_keywords(
            text=test_text,
            max_keywords=5,
            model_name="deepseek"
        )
        
        print(f"[成功] DeepSeek关键词提取成功")
        print(f"   输入文本: {test_text.strip()}")
        print(f"   提取关键词: {', '.join(keywords)}")
        
    except Exception as e:
        print(f"[失败] DeepSeek关键词提取失败: {e}")
    
    print("\n" + "=" * 60)
    print("DeepSeek API密钥测试完成")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_deepseek_api())