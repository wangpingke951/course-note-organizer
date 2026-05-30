#!/usr/bin/env python3
"""
向量数据库初始化脚本

使用方式:
    python scripts/init_vector_db.py
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from vector_db.client import VectorDBClient
from core.logging import get_logger

logger = get_logger(__name__)

def init_vector_database():
    """初始化向量数据库"""
    try:
        logger.info("开始初始化向量数据库...")
        
        # 创建向量数据库客户端（会自动初始化）
        client = VectorDBClient()
        
        logger.info("向量数据库初始化完成")
        return True
        
    except Exception as e:
        logger.error(f"向量数据库初始化失败: {str(e)}")
        return False

def test_embedding_functionality():
    """测试嵌入功能"""
    try:
        logger.info("测试嵌入功能...")
        
        client = VectorDBClient()
        
        # 测试单个文本嵌入
        test_text = "这是一个测试文本，用于验证嵌入功能是否正常工作。"
        embedding = client.create_embedding(test_text)
        
        logger.info(f"单个文本嵌入测试成功，向量维度: {len(embedding)}")
        
        # 测试批量文本嵌入
        test_texts = [
            "第一个测试文本",
            "第二个测试文本",
            "第三个测试文本"
        ]
        embeddings = client.create_embeddings_batch(test_texts)
        
        logger.info(f"批量文本嵌入测试成功，处理数量: {len(embeddings)}")
        
        # 测试添加嵌入向量
        success = client.add_embedding(
            record_id="test_record_001",
            user_id=1,
            content=test_text,
            source_type="test",
            metadata={"test": True}
        )
        
        if success:
            logger.info("添加嵌入向量测试成功")
        else:
            logger.error("添加嵌入向量测试失败")
            return False
        
        # 测试搜索功能
        results = client.search_similar(
            query="测试文本",
            user_id=1,
            top_k=3
        )
        
        logger.info(f"搜索功能测试成功，找到 {len(results)} 个结果")
        
        return True
        
    except Exception as e:
        logger.error(f"嵌入功能测试失败: {str(e)}")
        return False

def test_embedding_service():
    """测试嵌入服务"""
    try:
        logger.info("测试嵌入服务...")
        
        from sqlalchemy.orm import Session
        from database.session import engine
        from services.embedding_service import EmbeddingService
        from database.models import User, Record
        
        with Session(engine) as session:
            # 创建测试用户
            user = User(
                username="vector_test_user",
                email="vector_test@example.com",
                hashed_password="test_password"
            )
            session.add(user)
            session.commit()
            
            # 创建测试记录
            record = Record(
                user_id=user.id,
                source_type="test",
                content="这是一个用于测试嵌入服务的记录内容。"
            )
            session.add(record)
            session.commit()
            
            # 测试嵌入服务
            service = EmbeddingService(session)
            
            # 测试单个记录处理
            result = service.process_record_embedding(record.id)
            logger.info(f"单个记录处理测试: {result['status']}")
            
            # 测试批量处理
            batch_result = service.process_batch_embeddings([record.id])
            logger.info(f"批量处理测试: 成功 {batch_result['success']} 个")
            
            # 测试搜索
            search_results = service.search_similar_records(
                user_id=user.id,
                query="测试内容",
                top_k=5
            )
            logger.info(f"搜索测试: 找到 {len(search_results)} 个结果")
            
            # 测试统计
            stats = service.get_embedding_stats(user_id=user.id)
            logger.info(f"统计测试: 总记录 {stats['processing_status']['total_records']}")
            
            # 清理测试数据
            session.delete(record)
            session.delete(user)
            session.commit()
        
        logger.info("嵌入服务测试完成")
        return True
        
    except Exception as e:
        logger.error(f"嵌入服务测试失败: {str(e)}")
        return False

def main():
    """主函数"""
    logger.info("开始向量数据库集成测试...")
    
    # 初始化向量数据库
    if not init_vector_database():
        logger.error("向量数据库初始化失败")
        sys.exit(1)
    
    # 测试嵌入功能
    if not test_embedding_functionality():
        logger.error("嵌入功能测试失败")
        sys.exit(1)
    
    # 测试嵌入服务
    if not test_embedding_service():
        logger.error("嵌入服务测试失败")
        sys.exit(1)
    
    logger.info("向量数据库集成测试全部完成")

if __name__ == "__main__":
    main()