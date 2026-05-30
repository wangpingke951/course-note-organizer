#!/usr/bin/env python3
"""
数据库初始化脚本

使用方式:
    python scripts/init_db.py
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from database.session import init_db, engine
from database.models import Base
from core.logging import get_logger

logger = get_logger(__name__)

def create_tables():
    """创建所有数据库表"""
    try:
        logger.info("开始创建数据库表...")
        Base.metadata.create_all(bind=engine)
        logger.info("数据库表创建完成")
        return True
    except Exception as e:
        logger.error(f"创建数据库表失败: {str(e)}")
        return False

def create_sample_data():
    """创建示例数据"""
    try:
        from sqlalchemy.orm import Session
        from database.models import User, Tag
        from core.security import get_password_hash
        
        logger.info("开始创建示例数据...")
        
        with Session(engine) as session:
            # 创建示例用户
            admin_user = User(
                username="admin",
                email="admin@example.com",
                hashed_password=get_password_hash("admin123"),
                is_admin=True
            )
            
            test_user = User(
                username="testuser",
                email="test@example.com",
                hashed_password=get_password_hash("test123")
            )
            
            session.add_all([admin_user, test_user])
            
            # 创建常用标签
            common_tags = [
                Tag(name="学习", description="学习相关笔记"),
                Tag(name="工作", description="工作相关笔记"),
                Tag(name="研究", description="研究相关笔记"),
                Tag(name="灵感", description="灵感记录"),
                Tag(name="待整理", description="需要整理的笔记")
            ]
            
            session.add_all(common_tags)
            session.commit()
            
            logger.info("示例数据创建完成")
            return True
            
    except Exception as e:
        logger.error(f"创建示例数据失败: {str(e)}")
        return False

def main():
    """主函数"""
    logger.info("开始数据库初始化...")
    
    # 创建数据目录
    data_dir = project_root / "data"
    data_dir.mkdir(exist_ok=True)
    
    # 创建数据库表
    if not create_tables():
        logger.error("数据库初始化失败")
        sys.exit(1)
    
    # 创建示例数据
    if not create_sample_data():
        logger.warning("示例数据创建失败，但数据库表已创建")
    
    logger.info("数据库初始化完成")

if __name__ == "__main__":
    main()