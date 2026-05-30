from fastapi import APIRouter, Depends, Body
from sqlalchemy.orm import Session
from services.classification_service import ClassificationService, CATEGORY_DESCRIPTIONS, CATEGORY_LABEL_MAP
from api.dependencies import get_current_user, get_db
from core.response import ApiResponse

router = APIRouter()


@router.post("/classification/classify", summary="自动分类文本", tags=["分类服务"])
async def classify_text(
    text: str = Body(..., embed=True, description="要分类的文本内容"),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """使用 BERT 嵌入相似度将文本分类为预定义分类"""
    try:
        if not text or not text.strip():
            return ApiResponse.error_response(
                error="文本内容为空",
                message="请提供要分类的文本",
                status_code=400,
            )

        service = ClassificationService()
        result = service.classify(text)

        if result is None:
            return ApiResponse.error_response(
                error="分类服务不可用",
                message="BERT 模型未就绪，分类失败",
                status_code=503,
            )

        return ApiResponse.success_response(
            data=result,
            message=f"分类完成: {CATEGORY_LABEL_MAP.get(result['category'], result['category'])}",
        )

    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="分类失败",
            status_code=500,
        )


@router.get("/classification/categories", summary="获取可用分类列表", tags=["分类服务"])
async def get_categories():
    """返回所有预定义分类及其中文标签"""
    categories = []
    for key in CATEGORY_DESCRIPTIONS:
        categories.append({
            "key": key,
            "label": CATEGORY_LABEL_MAP.get(key, key),
            "description": CATEGORY_DESCRIPTIONS[key],
        })

    return ApiResponse.success_response(
        data={"categories": categories},
        message="获取分类列表成功",
    )
