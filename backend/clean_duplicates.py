import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database.models import Record

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def clean_duplicate_records():
    """清理重复记录"""
    # 创建数据库引擎
    engine = create_engine('sqlite:///./data/database/note_sort.db')
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        # 获取所有记录，按内容和创建时间分组
        records = session.query(Record).order_by(Record.created_at).all()
        
        # 用于存储已处理的内容哈希
        seen_content = {}
        duplicates = []
        
        print(f"开始清理重复记录，共找到 {len(records)} 条记录")
        
        for record in records:
            # 使用内容作为唯一标识符
            content_key = record.content
            
            if content_key in seen_content:
                # 找到重复记录
                duplicates.append(record)
                print(f"找到重复记录: ID={record.id}, 创建时间={record.created_at}")
            else:
                # 记录第一次出现的记录
                seen_content[content_key] = record.id
        
        # 删除重复记录
        if duplicates:
            print(f"共找到 {len(duplicates)} 条重复记录，开始删除...")
            for record in duplicates:
                session.delete(record)
            session.commit()
            print(f"成功删除 {len(duplicates)} 条重复记录")
        else:
            print("没有发现重复记录")
            
    except Exception as e:
        print(f"清理重复记录时出错: {str(e)}")
        session.rollback()
    finally:
        session.close()

if __name__ == "__main__":
    clean_duplicate_records()