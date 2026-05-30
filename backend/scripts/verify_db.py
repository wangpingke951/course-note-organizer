#!/usr/bin/env python3
"""
数据库验证脚本

使用方式:
    python scripts/verify_db.py
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from database.session import engine
from database.models import Base
from core.logging import get_logger

logger = get_logger(__name__)

def check_database_connection():
    """检查数据库连接"""
    try:
        # 使用engine的connect方法测试连接
        conn = engine.connect()
        conn.close()
        logger.info("数据库连接正常")
        return True
    except Exception as e:
        logger.error(f"数据库连接失败: {str(e)}")
        return False

def check_tables_exist():
    """检查数据库表是否存在"""
    try:
        # 获取所有表名
        inspector = inspect(engine)
        existing_tables = inspector.get_table_names()
        
        # 获取预期的表名
        expected_tables = [table.name for table in Base.metadata.tables.values()]
        
        logger.info(f"现有表: {existing_tables}")
        logger.info(f"预期表: {expected_tables}")
        
        # 检查缺失的表
        missing_tables = set(expected_tables) - set(existing_tables)
        if missing_tables:
            logger.warning(f"缺失的表: {missing_tables}")
            return False
        
        # 检查多余的表
        extra_tables = set(existing_tables) - set(expected_tables)
        if extra_tables:
            logger.warning(f"多余的表: {extra_tables}")
        
        logger.info("数据库表检查完成")
        return True
        
    except Exception as e:
        logger.error(f"检查数据库表失败: {str(e)}")
        return False

def check_table_structure():
    """检查表结构"""
    try:
        inspector = inspect(engine)
        
        for table_name in Base.metadata.tables.keys():
            logger.info(f"检查表结构: {table_name}")
            
            # 获取表的列信息
            columns = inspector.get_columns(table_name)
            column_names = [col['name'] for col in columns]
            
            # 获取预期的列名
            expected_columns = [col.name for col in Base.metadata.tables[table_name].columns]
            
            # 检查缺失的列
            missing_columns = set(expected_columns) - set(column_names)
            if missing_columns:
                logger.error(f"表 {table_name} 缺失列: {missing_columns}")
                return False
            
            # 检查多余的列
            extra_columns = set(column_names) - set(expected_columns)
            if extra_columns:
                logger.warning(f"表 {table_name} 有多余列: {extra_columns}")
        
        logger.info("表结构检查完成")
        return True
        
    except Exception as e:
        logger.error(f"检查表结构失败: {str(e)}")
        return False

def check_sample_data():
    """检查示例数据"""
    try:
        from sqlalchemy.orm import Session
        from database.models import User
        
        with Session(engine) as session:
            # 检查用户数量
            user_count = session.query(User).count()
            logger.info(f"用户数量: {user_count}")
            
            # 检查管理员用户
            admin_users = session.query(User).filter(User.is_admin == True).all()
            logger.info(f"管理员用户数量: {len(admin_users)}")
            
            if user_count > 0:
                logger.info("示例数据存在")
                return True
            else:
                logger.warning("没有示例数据")
                return False
                
    except Exception as e:
        logger.error(f"检查示例数据失败: {str(e)}")
        return False

from sqlalchemy import inspect

def main():
    """主函数"""
    logger.info("开始数据库验证...")
    
    # 检查数据库连接
    if not check_database_connection():
        logger.error("数据库验证失败: 连接异常")
        sys.exit(1)
    
    # 检查表是否存在
    if not check_tables_exist():
        logger.error("数据库验证失败: 表缺失")
        sys.exit(1)
    
    # 检查表结构
    if not check_table_structure():
        logger.error("数据库验证失败: 表结构异常")
        sys.exit(1)
    
    # 检查示例数据
    if not check_sample_data():
        logger.warning("数据库验证通过，但示例数据缺失")
    else:
        logger.info("数据库验证通过")

if __name__ == "__main__":
    main()