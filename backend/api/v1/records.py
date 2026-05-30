from fastapi import APIRouter, Depends, Query, Body, HTTPException
from typing import List, Optional
from sqlalchemy.orm import Session
from core.response import ApiResponse, PaginatedResponse
from api.dependencies import get_current_user, get_db
from services.record_service import RecordService

router = APIRouter()

@router.post("/records", summary="创建记录", tags=["记录管理"])
async def create_record(
    data: dict = Body(...),
    # current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建新记录"""
    try:
        service = RecordService(db)

        # 暂时使用固定用户ID
        user_id = 1

        record = service.create_record(
            user_id=user_id,
            source_type=data.get("source_type", "text"),
            content=data.get("content", ""),
            summary=data.get("summary"),
            tags=data.get("tags"),
            metadata=data.get("metadata")
        )
        
        return ApiResponse.success_response(
            data=record,
            message="记录创建成功"
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/records/{record_id}", summary="获取记录详情", tags=["记录管理"])
async def get_record(
    record_id: int,
    # current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取单个记录详情"""
    try:
        service = RecordService(db)
        
        # 暂时使用固定用户ID
        user_id = 1
        
        record = service.get_record(record_id, user_id)
        
        if not record:
            raise HTTPException(status_code=404, detail="记录不存在")
        
        return ApiResponse.success_response(
            data=record,
            message="记录获取成功"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/records", summary="获取记录列表", tags=["记录管理"])
async def get_records(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    source_type: Optional[str] = Query(None),
    tags: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    # current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取记录列表（分页）"""
    try:
        service = RecordService(db)
        
        # 暂时使用固定用户ID
        user_id = 1
        
        tag_list = tags.split(",") if tags else None
        
        result = service.get_user_records(
            user_id=user_id,
            page=page,
            page_size=page_size,
            source_type=source_type,
            search_query=search,
            tags=tag_list
        )
        
        return PaginatedResponse.from_paginated_data(
            items=result.get("records", []),
            total=result.get("pagination", {}).get("total_count", 0),
            page=page,
            page_size=page_size,
            message="记录列表获取成功"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/records/{record_id}", summary="更新记录", tags=["记录管理"])
async def update_record(
    record_id: int,
    updates: dict = Body(...),
    # current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新记录"""
    try:
        service = RecordService(db)

        # 暂时使用固定用户ID
        user_id = 1

        # 映射前端字段名到后端字段名
        if "metadata" in updates and "record_metadata" not in updates:
            updates["record_metadata"] = updates.pop("metadata")

        record = service.update_record(
            record_id=record_id,
            user_id=user_id,
            updates=updates
        )
        
        if not record:
            raise HTTPException(status_code=404, detail="记录不存在")
        
        return ApiResponse.success_response(
            data=record,
            message="记录更新成功"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/records/{record_id}", summary="删除记录", tags=["记录管理"])
async def delete_record(
    record_id: int,
    # current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除记录"""
    try:
        service = RecordService(db)
        
        # 暂时使用固定用户ID
        user_id = 1
        
        success = service.delete_record(record_id, user_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="记录不存在")
        
        return ApiResponse.success_response(
            message="记录删除成功"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
