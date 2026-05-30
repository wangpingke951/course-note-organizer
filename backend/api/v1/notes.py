from typing import Optional, List
from fastapi import APIRouter, Depends, Body, Query
from sqlalchemy.orm import Session
from services.note_service import NoteService
from api.dependencies import get_current_user, get_db
from core.response import ApiResponse

router = APIRouter()

@router.post("/notes", summary="创建笔记", tags=["笔记管理"])
async def create_note(
    title: str = Body(..., embed=True),
    content: str = Body(..., embed=True),
    category: Optional[str] = Body(None),
    tags: Optional[List[str]] = Body(None),
    is_template: bool = Body(False),
    template_schema: Optional[dict] = Body(None),
    record_ids: Optional[List[int]] = Body(None),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建新笔记"""
    try:
        service = NoteService(db)
        
        note = service.create_note(
            user_id=int(current_user["user_id"]),
            title=title,
            content=content,
            category=category,
            tags=tags,
            is_template=is_template,
            template_schema=template_schema,
            record_ids=record_ids
        )
        
        return ApiResponse.success_response(
            data=note,
            message="笔记创建成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="笔记创建失败",
            status_code=500
        )

@router.get("/notes/{note_id}", summary="获取笔记详情", tags=["笔记管理"])
async def get_note(
    note_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取笔记详情"""
    try:
        service = NoteService(db)
        
        note = service.get_note(note_id, int(current_user["user_id"]))
        
        return ApiResponse.success_response(
            data=note,
            message="获取笔记成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="获取笔记失败",
            status_code=404
        )

@router.get("/notes", summary="获取笔记列表", tags=["笔记管理"])
async def get_notes(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: Optional[str] = Query(None),
    tags: Optional[List[str]] = Query(None),
    search_query: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户的笔记列表"""
    try:
        service = NoteService(db)
        
        result = service.get_user_notes(
            user_id=int(current_user["user_id"]),
            page=page,
            page_size=page_size,
            category=category,
            tags=tags,
            search_query=search_query
        )
        
        return ApiResponse.success_response(
            data=result,
            message="获取笔记列表成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="获取笔记列表失败",
            status_code=500
        )

@router.put("/notes/{note_id}", summary="更新笔记", tags=["笔记管理"])
async def update_note(
    note_id: int,
    updates: dict = Body(...),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新笔记"""
    try:
        service = NoteService(db)
        
        note = service.update_note(
            note_id=note_id,
            user_id=int(current_user["user_id"]),
            updates=updates
        )
        
        return ApiResponse.success_response(
            data=note,
            message="笔记更新成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="笔记更新失败",
            status_code=400
        )

@router.delete("/notes/{note_id}", summary="删除笔记", tags=["笔记管理"])
async def delete_note(
    note_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除笔记"""
    try:
        service = NoteService(db)
        
        result = service.delete_note(note_id, int(current_user["user_id"]))
        
        return ApiResponse.success_response(
            data={"deleted": result},
            message="笔记删除成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="笔记删除失败",
            status_code=404
        )

@router.post("/notes/{note_id}/link-records", summary="关联记录到笔记", tags=["笔记管理"])
async def link_records_to_note(
    note_id: int,
    record_ids: List[int] = Body(..., embed=True),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """将记录关联到笔记"""
    try:
        service = NoteService(db)
        
        result = service.link_records_to_note(
            note_id=note_id,
            user_id=int(current_user["user_id"]),
            record_ids=record_ids
        )
        
        return ApiResponse.success_response(
            data=result,
            message="记录关联成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="记录关联失败",
            status_code=400
        )

@router.post("/notes/{note_id}/unlink-records", summary="取消关联记录", tags=["笔记管理"])
async def unlink_records_from_note(
    note_id: int,
    record_ids: List[int] = Body(..., embed=True),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """从笔记中取消关联记录"""
    try:
        service = NoteService(db)
        
        result = service.unlink_records_from_note(
            note_id=note_id,
            user_id=int(current_user["user_id"]),
            record_ids=record_ids
        )
        
        return ApiResponse.success_response(
            data=result,
            message="记录取消关联成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="记录取消关联失败",
            status_code=400
        )

@router.get("/notes/statistics", summary="获取笔记统计", tags=["笔记管理"])
async def get_note_statistics(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取笔记统计信息"""
    try:
        service = NoteService(db)
        
        statistics = service.get_note_statistics(int(current_user["user_id"]))
        
        return ApiResponse.success_response(
            data=statistics,
            message="获取笔记统计成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="获取笔记统计失败",
            status_code=500
        )

@router.get("/notes/categories", summary="获取笔记分类列表", tags=["笔记管理"])
async def get_note_categories(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户的笔记分类列表"""
    try:
        service = NoteService(db)
        
        # 获取用户的所有笔记
        notes = service.note_repo.get_by_user(int(current_user["user_id"]), limit=1000)
        
        # 提取分类
        categories = set()
        for note in notes:
            if note.category:
                categories.add(note.category)
        
        return ApiResponse.success_response(
            data={"categories": list(categories)},
            message="获取分类列表成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="获取分类列表失败",
            status_code=500
        )