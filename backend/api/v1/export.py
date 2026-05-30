from fastapi import APIRouter, Depends, HTTPException
from typing import Optional, List
from sqlalchemy.orm import Session
from core.response import ApiResponse
from api.dependencies import get_db
from services.note_service import NoteService
from database.models import Note
from repositories.note_repository import NoteRepository

router = APIRouter()


def _format_note_as_markdown(note_data: dict) -> str:
    """将笔记格式化为 Markdown"""
    lines = []
    lines.append(f"# {note_data['title']}")
    lines.append("")

    if note_data.get("category"):
        lines.append(f"> **分类**: {note_data['category']}")
    if note_data.get("tags"):
        lines.append(f"> **标签**: {', '.join(note_data['tags'])}")
    if note_data.get("created_at"):
        lines.append(f"> **创建时间**: {note_data['created_at']}")
    if note_data.get("updated_at"):
        lines.append(f"> **更新时间**: {note_data['updated_at']}")
    linked = note_data.get("linked_records", [])
    if linked:
        lines.append(f"> **关联记录**: {len(linked)} 条")

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(note_data.get("content", ""))
    lines.append("")

    if linked:
        lines.append("---")
        lines.append("## 关联记录")
        for rec in linked:
            title = rec.get("title") or rec.get("content", "")[:50]
            lines.append(f"- {title}")

    return "\n".join(lines)


def _format_note_as_text(note_data: dict) -> str:
    """将笔记格式化为纯文本"""
    lines = []
    lines.append(f"标题: {note_data['title']}")
    if note_data.get("category"):
        lines.append(f"分类: {note_data['category']}")
    if note_data.get("tags"):
        lines.append(f"标签: {', '.join(note_data['tags'])}")
    if note_data.get("created_at"):
        lines.append(f"创建时间: {note_data['created_at']}")
    lines.append("")
    lines.append("=" * 40)
    lines.append("")
    lines.append(note_data.get("content", ""))
    return "\n".join(lines)


_FORMATTERS = {
    "markdown": _format_note_as_markdown,
    "text": _format_note_as_text,
}

_EXTENSIONS = {
    "markdown": "md",
    "text": "txt",
}

_MIME_TYPES = {
    "markdown": "text/markdown",
    "text": "text/plain",
}


@router.post("/export", summary="导出笔记", tags=["导出服务"])
async def export_note(
    data: dict,
    db: Session = Depends(get_db)
):
    """导出笔记到指定格式"""
    note_id = data.get("note_id")
    fmt = data.get("format", "markdown")
    include_sources = data.get("include_sources", False)

    if not note_id:
        raise HTTPException(status_code=400, detail="缺少笔记ID")

    if fmt not in _FORMATTERS:
        raise HTTPException(status_code=400, detail=f"不支持的导出格式: {fmt}")

    try:
        note_repo = NoteRepository(db)
        note = note_repo.get(int(note_id))

        if not note:
            raise HTTPException(status_code=404, detail="笔记不存在")

        # 构建笔记数据
        note_data = {
            "id": note.id,
            "title": note.title,
            "content": note.content,
            "category": note.category,
            "tags": note.tags or [],
            "created_at": note.created_at.isoformat() if note.created_at else "",
            "updated_at": note.updated_at.isoformat() if note.updated_at else "",
        }

        if include_sources:
            service = NoteService(db)
            linked_records = service._get_linked_records(note.id)

            # 安全转换关联记录
            safe_records = []
            for rec in linked_records:
                if isinstance(rec, dict):
                    safe_records.append(rec)
                elif hasattr(rec, "to_dict"):
                    safe_records.append(rec.to_dict())
                else:
                    safe_records.append({"id": rec.id, "content": getattr(rec, "content", "")})
            note_data["linked_records"] = safe_records

        content = _FORMATTERS[fmt](note_data)
        ext = _EXTENSIONS[fmt]

        return ApiResponse.success_response(data={
            "content": content,
            "filename": f"{note.title}.{ext}",
            "format": fmt,
            "mime_type": _MIME_TYPES[fmt],
            "include_sources": include_sources,
            "sources_count": len(note_data.get("linked_records", [])),
        })

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/export/batch", summary="批量导出笔记", tags=["导出服务"])
async def export_notes_batch(
    data: dict,
    db: Session = Depends(get_db)
):
    """批量导出笔记"""
    note_ids = data.get("note_ids", [])
    fmt = data.get("format", "markdown")

    if not note_ids:
        raise HTTPException(status_code=400, detail="请选择要导出的笔记")

    if fmt not in _FORMATTERS:
        raise HTTPException(status_code=400, detail=f"不支持的导出格式: {fmt}")

    try:
        note_repo = NoteRepository(db)
        ext = _EXTENSIONS[fmt]
        exports = []

        for nid in note_ids:
            note = note_repo.get(int(nid))
            if not note:
                continue

            note_data = {
                "id": note.id,
                "title": note.title,
                "content": note.content,
                "category": note.category,
                "tags": note.tags or [],
                "created_at": note.created_at.isoformat() if note.created_at else "",
                "updated_at": note.updated_at.isoformat() if note.updated_at else "",
            }
            content = _FORMATTERS[fmt](note_data)
            exports.append({
                "note_id": note.id,
                "filename": f"{note.title}.{ext}",
                "content": content,
                "size": len(content.encode("utf-8")),
            })

        return ApiResponse.success_response(data={
            "format": fmt,
            "files": exports,
            "total_count": len(exports),
            "total_size": sum(f["size"] for f in exports),
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
