from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from core.response import ApiResponse
from api.dependencies import get_current_user, get_db
from database.models import Record, Note, AIProcessingLog

router = APIRouter()


@router.get("/dashboard", summary="获取仪表盘数据", tags=["仪表盘"])
async def get_dashboard(
    db: Session = Depends(get_db)
):
    """获取首页仪表盘统计数据"""
    try:
        user_id = 1  # 暂时使用固定用户ID

        # 记录统计
        total_records = db.query(func.count(Record.id)).filter(Record.user_id == user_id).scalar() or 0

        # 笔记统计
        total_notes = db.query(func.count(Note.id)).filter(Note.user_id == user_id).scalar() or 0

        # AI生成的笔记数（统计所有笔记，因为系统核心功能就是用AI整理记录为笔记）
        organized_notes = total_notes

        # AI使用次数
        ai_usage = db.query(func.count(AIProcessingLog.id)).scalar() or 0

        # 最近活动：合并最近的记录和笔记
        recent_records = (
            db.query(Record.id, Record.content, Record.created_at)
            .filter(Record.user_id == user_id)
            .order_by(Record.created_at.desc())
            .limit(5)
            .all()
        )
        recent_notes = (
            db.query(Note.id, Note.title, Note.created_at)
            .filter(Note.user_id == user_id)
            .order_by(Note.created_at.desc())
            .limit(5)
            .all()
        )

        activities = []
        for r in recent_records:
            content_preview = r.content[:50] if r.content else ""
            activities.append({
                "id": f"record_{r.id}",
                "type": "record",
                "title": content_preview,
                "action": "添加了记录",
                "time": r.created_at.isoformat() if r.created_at else "",
            })
        for n in recent_notes:
            activities.append({
                "id": f"note_{n.id}",
                "type": "note",
                "title": n.title or "",
                "action": "创建了笔记",
                "time": n.created_at.isoformat() if n.created_at else "",
            })

        # 按时间排序
        activities.sort(key=lambda x: x["time"], reverse=True)
        activities = activities[:5]

        # 格式化时间为相对时间
        now = datetime.utcnow()
        for a in activities:
            if a["time"]:
                try:
                    t = datetime.fromisoformat(a["time"])
                    delta = now - t
                    if delta.days > 7:
                        a["time"] = f"{delta.days // 7}周前"
                    elif delta.days > 0:
                        a["time"] = f"{delta.days}天前"
                    elif delta.seconds >= 3600:
                        a["time"] = f"{delta.seconds // 3600}小时前"
                    else:
                        a["time"] = f"{max(1, delta.seconds // 60)}分钟前"
                except Exception:
                    a["time"] = "未知"

        return ApiResponse.success_response(data={
            "stats": {
                "totalRecords": total_records,
                "totalNotes": total_notes,
                "organizedNotes": organized_notes,
                "aiUsage": ai_usage,
            },
            "recentActivities": activities,
        })

    except Exception as e:
        return ApiResponse.error_response(
            error=str(e), message="获取仪表盘数据失败", status_code=500
        )
