from fastapi import APIRouter, Depends, HTTPException
from typing import List
from sqlalchemy.orm import Session
from sqlalchemy import func
from core.response import ApiResponse
from api.dependencies import get_current_user, get_db
from database.models import Tag
from repositories.base import BaseRepository

router = APIRouter()


class _TagRepository(BaseRepository[Tag]):
    def __init__(self, db: Session):
        super().__init__(Tag, db)

    def get_all_tags(self) -> List[Tag]:
        return self.db.query(Tag).order_by(Tag.name).all()

    def get_popular_tags(self, limit: int = 20) -> List[Tag]:
        from database.models import RecordTag
        return (
            self.db.query(Tag)
            .outerjoin(RecordTag, Tag.id == RecordTag.tag_id)
            .group_by(Tag.id)
            .order_by(func.count(RecordTag.id).desc())
            .limit(limit)
            .all()
        )


@router.get("/tags", summary="获取所有标签", tags=["标签管理"])
async def get_tags(
    popular: bool = False,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """获取标签列表，支持按热门程度排序"""
    repo = _TagRepository(db)
    tags = repo.get_popular_tags(limit=limit) if popular else repo.get_all_tags()
    return ApiResponse.success_response(
        data=[{"id": t.id, "name": t.name, "color": t.color, "description": t.description} for t in tags],
        message="标签列表获取成功"
    )


@router.post("/tags", summary="创建标签", tags=["标签管理"])
async def create_tag(
    data: dict,
    db: Session = Depends(get_db)
):
    """创建新标签"""
    repo = _TagRepository(db)
    name = data.get("name", "").strip()
    if not name:
        raise HTTPException(status_code=400, detail="标签名称不能为空")
    existing = repo.first_by(name=name)
    if existing:
        raise HTTPException(status_code=400, detail="标签已存在")
    tag = repo.create({
        "name": name,
        "color": data.get("color"),
        "description": data.get("description"),
    })
    return ApiResponse.success_response(
        data={"id": tag.id, "name": tag.name, "color": tag.color, "description": tag.description},
        message="标签创建成功"
    )


@router.delete("/tags/{tag_id}", summary="删除标签", tags=["标签管理"])
async def delete_tag(
    tag_id: int,
    db: Session = Depends(get_db)
):
    """删除标签"""
    repo = _TagRepository(db)
    tag = repo.get(tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="标签不存在")
    repo.delete(tag_id)
    return ApiResponse.success_response(message="标签删除成功")
