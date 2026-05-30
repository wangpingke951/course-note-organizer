from typing import TypeVar, Generic, List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import desc
from database.models import BaseModel
from core.exceptions import NotFoundException

ModelType = TypeVar("ModelType", bound=BaseModel)

class BaseRepository(Generic[ModelType]):
    """基础仓储类，提供通用的CRUD操作"""
    
    def __init__(self, model: type[ModelType], db: Session):
        self.model = model
        self.db = db
    
    def get(self, id: int) -> Optional[ModelType]:
        """根据ID获取记录"""
        return self.db.query(self.model).filter(self.model.id == id).first()
    
    def get_by_id_or_404(self, id: int) -> ModelType:
        """根据ID获取记录，不存在则抛出404异常"""
        obj = self.get(id)
        if not obj:
            raise NotFoundException(detail=f"{self.model.__name__} with id {id} not found")
        return obj
    
    def list(
        self, 
        skip: int = 0, 
        limit: int = 100,
        order_by: Optional[str] = None,
        descending: bool = True
    ) -> List[ModelType]:
        """获取记录列表"""
        query = self.db.query(self.model)
        
        if order_by:
            column = getattr(self.model, order_by, None)
            if column:
                query = query.order_by(desc(column) if descending else column)
        
        return query.offset(skip).limit(limit).all()
    
    def create(self, obj_in: Dict[str, Any]) -> ModelType:
        """创建新记录"""
        obj = self.model(**obj_in)
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj
    
    def update(self, id: int, obj_in: Dict[str, Any]) -> ModelType:
        """更新记录"""
        obj = self.get_by_id_or_404(id)
        obj.update(**obj_in)
        self.db.commit()
        self.db.refresh(obj)
        return obj
    
    def delete(self, id: int) -> bool:
        """删除记录"""
        obj = self.get_by_id_or_404(id)
        self.db.delete(obj)
        self.db.commit()
        return True
    
    def count(self) -> int:
        """获取记录总数"""
        return self.db.query(self.model).count()
    
    def filter_by(self, **kwargs) -> List[ModelType]:
        """根据条件过滤记录"""
        return self.db.query(self.model).filter_by(**kwargs).all()
    
    def first_by(self, **kwargs) -> Optional[ModelType]:
        """根据条件获取第一条记录"""
        return self.db.query(self.model).filter_by(**kwargs).first()
    
    def exists(self, **kwargs) -> bool:
        """检查记录是否存在"""
        return self.db.query(self.model).filter_by(**kwargs).first() is not None
    
    def bulk_create(self, objs_in: List[Dict[str, Any]]) -> List[ModelType]:
        """批量创建记录"""
        objs = [self.model(**obj_in) for obj_in in objs_in]
        self.db.add_all(objs)
        self.db.commit()
        for obj in objs:
            self.db.refresh(obj)
        return objs
    
    def bulk_delete(self, ids: List[int]) -> int:
        """批量删除记录"""
        deleted_count = self.db.query(self.model).filter(self.model.id.in_(ids)).delete(
            synchronize_session=False
        )
        self.db.commit()
        return deleted_count