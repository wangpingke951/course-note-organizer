from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class BaseModel(Base):
    """基础模型类，包含所有模型的通用字段"""
    __abstract__ = True
    
    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    def to_dict(self):
        """将模型转换为字典"""
        return {
            column.name: getattr(self, column.name)
            for column in self.__table__.columns
        }
    
    def update(self, **kwargs):
        """更新模型字段"""
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        return self

class User(BaseModel):
    """用户模型"""
    __tablename__ = "users"
    
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    preferences = Column(JSON, default=dict)  # 用户偏好设置
    
    # 关系
    records = relationship("Record", back_populates="user")
    notes = relationship("Note", back_populates="user")

class Record(BaseModel):
    """记录模型（碎片化笔记）"""
    __tablename__ = "records"
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    source_type = Column(String(20), nullable=False)  # screenshot, url, file, voice
    content = Column(Text, nullable=False)  # 原始内容
    processed_content = Column(Text)  # 处理后的内容
    summary = Column(String(200))  # 自动生成的摘要
    tags = Column(JSON, default=list)  # 自动生成的标签
    record_metadata = Column(JSON, default=dict)  # 元数据（文件名、URL、大小等）
    embedding_id = Column(String(100))  # 向量嵌入ID
    
    # 关系
    user = relationship("User", back_populates="records")
    note_records = relationship("NoteRecord", back_populates="record", cascade="all, delete")

class Note(BaseModel):
    """笔记模型（整理后的笔记）"""
    __tablename__ = "notes"
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)  # Markdown格式内容
    tags = Column(JSON, default=list)
    category = Column(String(50))  # 笔记分类
    is_template = Column(Boolean, default=False)  # 是否为模板
    template_schema = Column(JSON)  # 模板结构定义
    
    # 关系
    user = relationship("User", back_populates="notes")
    note_records = relationship("NoteRecord", back_populates="note")

class NoteRecord(BaseModel):
    """笔记-记录关联模型"""
    __tablename__ = "note_records"
    
    note_id = Column(Integer, ForeignKey("notes.id"), nullable=False)
    record_id = Column(Integer, ForeignKey("records.id"), nullable=False)
    citation_info = Column(JSON)  # 引用信息（在笔记中的位置等）
    
    # 关系
    note = relationship("Note", back_populates="note_records")
    record = relationship("Record", back_populates="note_records")

class Tag(BaseModel):
    """标签模型"""
    __tablename__ = "tags"
    
    name = Column(String(50), unique=True, index=True, nullable=False)
    color = Column(String(7))  # 标签颜色（十六进制）
    description = Column(String(200))

class RecordTag(BaseModel):
    """记录-标签关联模型"""
    __tablename__ = "record_tags"
    
    record_id = Column(Integer, ForeignKey("records.id"), nullable=False)
    tag_id = Column(Integer, ForeignKey("tags.id"), nullable=False)
    
    # 关系
    record = relationship("Record")
    tag = relationship("Tag")

class NoteTag(BaseModel):
    """笔记-标签关联模型"""
    __tablename__ = "note_tags"
    
    note_id = Column(Integer, ForeignKey("notes.id"), nullable=False)
    tag_id = Column(Integer, ForeignKey("tags.id"), nullable=False)
    
    # 关系
    note = relationship("Note")
    tag = relationship("Tag")

class SyncHistory(BaseModel):
    """同步历史模型"""
    __tablename__ = "sync_history"
    
    sync_type = Column(String(20), nullable=False)  # git, webdav, export
    action = Column(String(20), nullable=False)  # push, pull, upload, download
    status = Column(String(20), nullable=False)  # success, failed, partial
    details = Column(JSON)  # 同步详情
    file_count = Column(Integer, default=0)
    total_size = Column(Integer, default=0)
    error_message = Column(Text)

class AIProcessingLog(BaseModel):
    """AI处理日志模型"""
    __tablename__ = "ai_processing_logs"
    
    model_type = Column(String(50), nullable=False)  # embedding, classification, generation
    model_name = Column(String(100), nullable=False)
    input_data = Column(Text)
    output_data = Column(Text)
    processing_time = Column(Integer)  # 处理时间（毫秒）
    success = Column(Boolean, default=True)
    error_message = Column(Text)
    ai_metadata = Column(JSON)  # 额外元数据