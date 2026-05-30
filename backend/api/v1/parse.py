from typing import Optional
from fastapi import APIRouter, Depends, Body, UploadFile, File, Form
from sqlalchemy.orm import Session
from services.parse_service import ParseService
from api.dependencies import get_current_user, get_db
from core.response import ApiResponse

router = APIRouter()

@router.post("/parse/text", summary="解析文本", tags=["解析服务"])
async def parse_text(
    content: str = Body(..., embed=True, description="要解析的文本内容"),
    metadata: Optional[dict] = Body(None),
    # current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """解析文本内容，生成结构化记录"""
    try:
        if not content or not content.strip():
            return ApiResponse.error_response(
                error="文本内容为空",
                message="请输入有效的文本内容",
                status_code=400
            )
        
        service = ParseService(db)
        # 暂时使用固定用户ID
        user_id = 1
        result = service.parse_text(
            content=content,
            user_id=user_id,
            metadata=metadata
        )
        
        return ApiResponse.success_response(
            data=result,
            message="文本解析成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="文本解析失败",
            status_code=500
        )

@router.post("/parse/screenshot", summary="解析截图", tags=["解析服务"])
async def parse_screenshot(
    image: UploadFile = File(..., description="截图图像文件"),
    metadata: Optional[str] = Form(None),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """解析截图图像，提取文本内容"""
    try:
        # 验证文件类型
        if not image.content_type or not image.content_type.startswith('image/'):
            return ApiResponse.error_response(
                error="无效的文件类型",
                message="请上传有效的图像文件",
                status_code=400
            )

        # 解析 metadata 字符串为 dict
        parsed_metadata = None
        if metadata:
            import json
            try:
                parsed_metadata = json.loads(metadata)
            except json.JSONDecodeError:
                parsed_metadata = {"raw": metadata}

        # 读取文件内容
        image_data = await image.read()

        if len(image_data) == 0:
            return ApiResponse.error_response(
                error="文件内容为空",
                message="请上传有效的图像文件",
                status_code=400
            )

        # 调用解析服务
        service = ParseService(db)
        result = service.parse_screenshot(
            image_data=image_data,
            user_id=int(current_user["user_id"]),
            metadata=parsed_metadata
        )
        
        return ApiResponse.success_response(
            data=result,
            message="截图解析成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="截图解析失败",
            status_code=500
        )

@router.post("/parse/url", summary="解析URL", tags=["解析服务"])
async def parse_url(
    url: str = Body(..., embed=True, description="要解析的网页URL"),
    metadata: Optional[dict] = Body(None),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """解析网页URL，提取内容"""
    try:
        service = ParseService(db)
        result = service.parse_url(
            url=url,
            user_id=int(current_user["user_id"]),
            metadata=metadata
        )
        
        return ApiResponse.success_response(
            data=result,
            message="URL解析成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="URL解析失败",
            status_code=500
        )

@router.post("/parse/file", summary="解析文件", tags=["解析服务"])
async def parse_file(
    file: UploadFile = File(..., description="要解析的文件（PDF、DOCX、TXT等）"),
    metadata: Optional[str] = Form(None),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """解析文件内容，提取文本"""
    try:
        # 解析 metadata 字符串为 dict
        parsed_metadata = None
        if metadata:
            import json
            try:
                parsed_metadata = json.loads(metadata)
            except json.JSONDecodeError:
                parsed_metadata = {"raw": metadata}

        # 验证文件类型
        supported_types = [
            'application/pdf',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'application/msword',
            'text/plain'
        ]

        if file.content_type not in supported_types:
            return ApiResponse.error_response(
                error="不支持的文件类型",
                message="请上传PDF、DOCX或TXT文件",
                status_code=400
            )

        # 读取文件内容
        file_data = await file.read()

        if len(file_data) == 0:
            return ApiResponse.error_response(
                error="文件内容为空",
                message="请上传有效的文件",
                status_code=400
            )

        # 调用解析服务
        service = ParseService(db)
        result = service.parse_file(
            file_data=file_data,
            filename=file.filename or "unknown",
            user_id=int(current_user["user_id"]),
            metadata=parsed_metadata
        )
        
        return ApiResponse.success_response(
            data=result,
            message="文件解析成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="文件解析失败",
            status_code=500
        )

@router.post("/parse/voice", summary="解析语音", tags=["解析服务"])
async def parse_voice(
    audio: UploadFile = File(..., description="语音音频文件"),
    metadata: Optional[dict] = Body(None),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """解析语音文件，转录为文本"""
    try:
        # 验证文件类型
        if not audio.content_type or not audio.content_type.startswith('audio/'):
            return ApiResponse.error_response(
                error="无效的文件类型",
                message="请上传有效的音频文件",
                status_code=400
            )
        
        # 读取文件内容
        audio_data = await audio.read()
        
        if len(audio_data) == 0:
            return ApiResponse.error_response(
                error="文件内容为空",
                message="请上传有效的音频文件",
                status_code=400
            )
        
        # 调用解析服务
        service = ParseService(db)
        result = service.parse_voice(
            audio_data=audio_data,
            user_id=int(current_user["user_id"]),
            metadata=metadata
        )
        
        return ApiResponse.success_response(
            data=result,
            message="语音解析成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="语音解析失败",
            status_code=500
        )

@router.post("/parse/batch", summary="批量解析", tags=["解析服务"])
async def parse_batch(
    files: list[UploadFile] = File(..., description="批量文件列表"),
    source_type: str = Form(..., description="来源类型：screenshot/url/file/voice"),
    metadata: Optional[dict] = Body(None),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """批量解析多个文件"""
    try:
        if not files:
            return ApiResponse.error_response(
                error="文件列表为空",
                message="请上传至少一个文件",
                status_code=400
            )
        
        if source_type not in ["screenshot", "url", "file", "voice"]:
            return ApiResponse.error_response(
                error="无效的来源类型",
                message="来源类型必须是screenshot、url、file或voice",
                status_code=400
            )
        
        service = ParseService(db)
        results = []
        errors = []
        
        for i, file in enumerate(files):
            try:
                file_data = await file.read()
                
                if source_type == "screenshot":
                    result = service.parse_screenshot(
                        image_data=file_data,
                        user_id=int(current_user["user_id"]),
                        metadata=metadata
                    )
                elif source_type == "file":
                    result = service.parse_file(
                        file_data=file_data,
                        filename=file.filename or f"file_{i}",
                        user_id=int(current_user["user_id"]),
                        metadata=metadata
                    )
                elif source_type == "voice":
                    result = service.parse_voice(
                        audio_data=file_data,
                        user_id=int(current_user["user_id"]),
                        metadata=metadata
                    )
                else:
                    # URL类型需要特殊处理
                    continue
                
                results.append(result)
                
            except Exception as e:
                errors.append({
                    "filename": file.filename or f"file_{i}",
                    "error": str(e)
                })
        
        return ApiResponse.success_response(
            data={
                "total": len(files),
                "success": len(results),
                "failed": len(errors),
                "results": results,
                "errors": errors
            },
            message=f"批量解析完成，成功{len(results)}个，失败{len(errors)}个"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="批量解析失败",
            status_code=500
        )

@router.get("/parse/supported-formats", summary="获取支持的格式", tags=["解析服务"])
async def get_supported_formats():
    """获取解析服务支持的文件格式"""
    return ApiResponse.success_response(
        data={
            "screenshot": {
                "formats": ["png", "jpg", "jpeg", "gif", "bmp", "webp"],
                "mime_types": ["image/png", "image/jpeg", "image/gif", "image/bmp", "image/webp"]
            },
            "file": {
                "formats": ["pdf", "docx", "doc", "txt"],
                "mime_types": [
                    "application/pdf",
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    "application/msword",
                    "text/plain"
                ]
            },
            "voice": {
                "formats": ["wav", "mp3", "m4a", "ogg"],
                "mime_types": ["audio/wav", "audio/mpeg", "audio/mp4", "audio/ogg"]
            }
        },
        message="获取支持的格式成功"
    )