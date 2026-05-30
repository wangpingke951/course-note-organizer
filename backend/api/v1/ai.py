from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, Body, Query, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import json
import asyncio
from services.ai_service import AIService
from services.note_service import NoteService
from api.dependencies import get_current_user, get_db
from core.response import ApiResponse

router = APIRouter()

@router.websocket("/ws/ai/organize")
async def websocket_organize_notes(
    websocket: WebSocket,
    db: Session = Depends(get_db)
):
    """WebSocket接口：智能组织笔记（流式响应）"""
    await websocket.accept()
    
    try:
        # 接收初始参数
        data = await websocket.receive_text()
        params = json.loads(data)
        
        record_ids = params.get("record_ids", [])
        user_id = params.get("user_id")
        template_name = params.get("template_name", "default")
        instructions = params.get("instructions")
        model_name = params.get("model_name")
        
        if not user_id:
            await websocket.send_text(json.dumps({
                "type": "error",
                "content": "用户ID不能为空",
                "completed": True
            }))
            return
        
        # 创建AI服务实例
        ai_service = AIService(db)
        
        # 流式组织笔记
        async for chunk in ai_service.organize_notes(
            record_ids=record_ids,
            user_id=user_id,
            template_name=template_name,
            instructions=instructions,
            model_name=model_name
        ):
            await websocket.send_text(json.dumps(chunk))
            
            # 如果完成，结束连接
            if chunk.get("completed", False):
                break
                
    except WebSocketDisconnect:
        print("WebSocket连接断开")
    except Exception as e:
        await websocket.send_text(json.dumps({
            "type": "error",
            "content": f"组织失败: {str(e)}",
            "completed": True
        }))

@router.post("/ai/organize", summary="智能组织笔记", tags=["AI智能组织"])
async def organize_notes(
    record_ids: List[int] = Body(..., embed=True),
    template_name: str = Body("default", embed=True),
    instructions: Optional[str] = Body(None),
    model_name: Optional[str] = Body(None),
    auto_save: bool = Body(True, embed=True),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """HTTP接口：智能组织笔记（同步响应），自动保存为笔记"""
    try:
        if not record_ids:
            return ApiResponse.error_response(
                error="记录ID列表为空",
                message="请选择要组织的记录",
                status_code=400
            )

        ai_service = AIService(db)
        user_id = int(current_user["user_id"])

        # 收集所有流式响应内容
        full_content = ""
        async for chunk in ai_service.organize_notes(
            record_ids=record_ids,
            user_id=user_id,
            template_name=template_name,
            instructions=instructions,
            model_name=model_name
        ):
            if chunk["type"] == "content":
                full_content += chunk["content"]
            elif chunk["type"] == "error":
                return ApiResponse.error_response(
                    error=chunk["content"],
                    message="组织失败",
                    status_code=500
                )

        # 提取标题（取第一行 # 标题）
        lines = full_content.strip().split("\n")
        title = "AI整理笔记"
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("# ") and not stripped.startswith("## "):
                title = stripped[2:].strip()
                break

        # 自动保存为笔记
        note = None
        if auto_save:
            try:
                note_service = NoteService(db)
                note = note_service.create_note(
                    user_id=user_id,
                    title=title,
                    content=full_content,
                    category=template_name,
                    tags=["AI整理"],
                    record_ids=record_ids
                )
            except Exception as e:
                import logging
                logging.getLogger(__name__).error(f"自动保存笔记失败: {e}", exc_info=True)

        return ApiResponse.success_response(
            data={
                "content": full_content,
                "record_count": len(record_ids),
                "template": template_name,
                "note": note
            },
            message="笔记组织完成"
        )

    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="笔记组织失败",
            status_code=500
        )

@router.post("/ai/generate-from-template", summary="基于模板生成笔记", tags=["AI智能组织"])
async def generate_note_from_template(
    template_name: str = Body(..., embed=True),
    parameters: Optional[Dict[str, Any]] = Body(None),
    model_name: Optional[str] = Body(None),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """基于模板生成笔记"""
    try:
        ai_service = AIService(db)
        
        result = await ai_service.generate_note_from_template(
            template_name=template_name,
            user_id=int(current_user["user_id"]),
            parameters=parameters,
            model_name=model_name
        )
        
        return ApiResponse.success_response(
            data=result,
            message="笔记生成成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="笔记生成失败",
            status_code=500
        )

@router.post("/ai/summarize", summary="总结记录内容", tags=["AI智能组织"])
async def summarize_records(
    record_ids: List[int] = Body(..., embed=True),
    summary_type: str = Body("brief", embed=True),
    model_name: Optional[str] = Body(None),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """总结记录内容"""
    try:
        if not record_ids:
            return ApiResponse.error_response(
                error="记录ID列表为空",
                message="请选择要总结的记录",
                status_code=400
            )
        
        ai_service = AIService(db)
        
        result = await ai_service.summarize_records(
            record_ids=record_ids,
            user_id=int(current_user["user_id"]),
            summary_type=summary_type,
            model_name=model_name
        )
        
        return ApiResponse.success_response(
            data=result,
            message="记录总结完成"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="记录总结失败",
            status_code=500
        )

@router.post("/ai/extract-keywords", summary="提取关键词", tags=["AI智能组织"])
async def extract_keywords(
    text: str = Body(..., embed=True),
    max_keywords: int = Body(10, embed=True),
    model_name: Optional[str] = Body(None),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """从文本中提取关键词"""
    try:
        if not text or len(text.strip()) == 0:
            return ApiResponse.error_response(
                error="文本内容为空",
                message="请输入要提取关键词的文本",
                status_code=400
            )
        
        ai_service = AIService(db)
        
        keywords = await ai_service.extract_keywords(
            text=text,
            max_keywords=max_keywords,
            model_name=model_name
        )
        
        return ApiResponse.success_response(
            data={
                "text": text,
                "keywords": keywords,
                "keywords_count": len(keywords)
            },
            message="关键词提取完成"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="关键词提取失败",
            status_code=500
        )

@router.get("/ai/models", summary="获取可用模型", tags=["AI智能组织"])
async def get_available_models(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取可用的AI模型列表"""
    try:
        ai_service = AIService(db)
        models = ai_service.get_available_models()
        
        return ApiResponse.success_response(
            data={
                "models": models,
                "total_count": len(models)
            },
            message="模型列表获取成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="模型列表获取失败",
            status_code=500
        )

@router.get("/ai/templates", summary="获取可用模板", tags=["AI智能组织"])
async def get_available_templates(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取可用的模板列表"""
    try:
        ai_service = AIService(db)
        templates = ai_service.get_available_templates()
        
        return ApiResponse.success_response(
            data={
                "templates": templates,
                "total_count": len(templates)
            },
            message="模板列表获取成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="模板列表获取失败",
            status_code=500
        )

@router.get("/ai/usage-stats", summary="获取AI使用统计", tags=["AI智能组织"])
async def get_ai_usage_stats(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取AI使用统计信息"""
    try:
        ai_service = AIService(db)
        stats = ai_service.get_ai_usage_stats(int(current_user["user_id"]))
        
        return ApiResponse.success_response(
            data=stats,
            message="使用统计获取成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="使用统计获取失败",
            status_code=500
        )

@router.post("/ai/test-connection", summary="测试AI连接", tags=["AI智能组织"])
async def test_ai_connection(
    model_name: str = Body(..., embed=True),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """测试AI模型连接状态"""
    try:
        ai_service = AIService(db)
        
        # 获取模型配置
        models = ai_service.get_available_models()
        target_model = next((m for m in models if m["name"] == model_name), None)
        
        if not target_model:
            return ApiResponse.error_response(
                error="模型不存在",
                message=f"未找到模型: {model_name}",
                status_code=404
            )
        
        # 简单的连接测试
        test_text = "这是一条测试消息，用于验证AI模型连接。"
        
        try:
            # 尝试调用模型
            keywords = await ai_service.extract_keywords(
                text=test_text,
                max_keywords=3,
                model_name=model_name
            )
            
            return ApiResponse.success_response(
                data={
                    "model": model_name,
                    "status": "connected",
                    "test_result": keywords,
                    "provider": target_model["provider"]
                },
                message="AI模型连接测试成功"
            )
            
        except Exception as e:
            return ApiResponse.error_response(
                error=str(e),
                message="AI模型连接测试失败",
                status_code=500
            )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="连接测试失败",
            status_code=500
        )

@router.get("/ai/template-details/{template_name}", summary="获取模板详情", tags=["AI智能组织"])
async def get_template_details(
    template_name: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取特定模板的详细信息"""
    try:
        ai_service = AIService(db)
        
        # 获取模板配置
        templates = ai_service.get_available_templates()
        target_template = next((t for t in templates if t["name"] == template_name), None)
        
        if not target_template:
            return ApiResponse.error_response(
                error="模板不存在",
                message=f"未找到模板: {template_name}",
                status_code=404
            )
        
        # 获取模板的完整配置
        template_config = ai_service._get_template_config(template_name)
        
        return ApiResponse.success_response(
            data={
                "template": target_template,
                "full_config": template_config
            },
            message="模板详情获取成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="模板详情获取失败",
            status_code=500
        )

@router.post("/ai/batch-organize", summary="批量组织笔记", tags=["AI智能组织"])
async def batch_organize_notes(
    batch_requests: List[Dict[str, Any]] = Body(..., embed=True),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """批量组织多个笔记集合"""
    try:
        if not batch_requests:
            return ApiResponse.error_response(
                error="批量请求为空",
                message="请提供要批量组织的笔记集合",
                status_code=400
            )
        
        ai_service = AIService(db)
        results = []
        
        for i, request in enumerate(batch_requests):
            try:
                record_ids = request.get("record_ids", [])
                template_name = request.get("template_name", "default")
                instructions = request.get("instructions")
                
                # 收集组织结果
                full_content = ""
                async for chunk in ai_service.organize_notes(
                    record_ids=record_ids,
                    user_id=int(current_user["user_id"]),
                    template_name=template_name,
                    instructions=instructions
                ):
                    if chunk["type"] == "content":
                        full_content += chunk["content"]
                
                results.append({
                    "request_id": i,
                    "status": "success",
                    "content": full_content,
                    "record_count": len(record_ids),
                    "template": template_name
                })
                
            except Exception as e:
                results.append({
                    "request_id": i,
                    "status": "error",
                    "error": str(e),
                    "record_count": len(request.get("record_ids", [])),
                    "template": request.get("template_name", "default")
                })
        
        return ApiResponse.success_response(
            data={
                "batch_results": results,
                "total_requests": len(batch_requests),
                "successful_requests": len([r for r in results if r["status"] == "success"]),
                "failed_requests": len([r for r in results if r["status"] == "error"])
            },
            message="批量组织完成"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="批量组织失败",
            status_code=500
        )