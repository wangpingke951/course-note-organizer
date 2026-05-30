from typing import Optional, List
from fastapi import APIRouter, Depends, Body, Query
from sqlalchemy.orm import Session
from services.embedding_service import EmbeddingService
from api.dependencies import get_current_user, get_db
from core.response import ApiResponse

router = APIRouter()

@router.post("/embedding/process/{record_id}", summary="处理记录嵌入向量", tags=["嵌入服务"])
async def process_record_embedding(
    record_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """处理单个记录的嵌入向量生成"""
    try:
        service = EmbeddingService(db)
        result = service.process_record_embedding(record_id)
        
        return ApiResponse.success_response(
            data=result,
            message="嵌入向量处理成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="嵌入向量处理失败",
            status_code=500
        )

@router.post("/embedding/process/batch", summary="批量处理嵌入向量", tags=["嵌入服务"])
async def batch_process_embeddings(
    record_ids: List[int] = Body(..., embed=True),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """批量处理多个记录的嵌入向量"""
    try:
        if not record_ids:
            return ApiResponse.error_response(
                error="记录ID列表为空",
                message="请提供要处理的记录ID列表",
                status_code=400
            )
        
        service = EmbeddingService(db)
        result = service.batch_process_embeddings(record_ids)
        
        return ApiResponse.success_response(
            data=result,
            message=f"批量处理完成，成功{result['completed']}个，失败{result['failed']}个"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="批量处理失败",
            status_code=500
        )

@router.post("/embedding/search/similar", summary="相似性搜索", tags=["检索服务"])
async def search_similar_records(
    query: str = Body(..., embed=True),
    limit: int = Body(10, embed=True),
    threshold: float = Body(0.7, embed=True),
    filters: Optional[dict] = Body(None),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """基于向量相似性搜索记录"""
    try:
        if not query or len(query.strip()) == 0:
            return ApiResponse.error_response(
                error="查询内容为空",
                message="请输入搜索查询",
                status_code=400
            )
        
        service = EmbeddingService(db)
        results = service.search_similar_records(
            query=query,
            user_id=int(current_user["user_id"]),
            limit=limit,
            threshold=threshold,
            filters=filters
        )
        
        return ApiResponse.success_response(
            data={
                "query": query,
                "results": results,
                "total_count": len(results)
            },
            message=f"相似性搜索完成，找到 {len(results)} 个结果"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="相似性搜索失败",
            status_code=500
        )

@router.post("/embedding/search/hybrid", summary="混合搜索", tags=["检索服务"])
async def search_hybrid(
    query: str = Body(..., embed=True),
    vector_limit: int = Body(5, embed=True),
    text_limit: int = Body(5, embed=True),
    threshold: float = Body(0.7, embed=True),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """混合搜索（向量搜索 + 文本搜索）"""
    try:
        if not query or len(query.strip()) == 0:
            return ApiResponse.error_response(
                error="查询内容为空",
                message="请输入搜索查询",
                status_code=400
            )
        
        service = EmbeddingService(db)
        result = service.search_hybrid(
            query=query,
            user_id=int(current_user["user_id"]),
            vector_limit=vector_limit,
            text_limit=text_limit,
            threshold=threshold
        )
        
        return ApiResponse.success_response(
            data=result,
            message="混合搜索完成"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="混合搜索失败",
            status_code=500
        )

@router.post("/embedding/rag/context", summary="获取RAG上下文", tags=["检索服务"])
async def get_rag_context(
    query: str = Body(..., embed=True),
    record_ids: Optional[List[int]] = Body(None),
    time_range: Optional[dict] = Body(None),
    tags: Optional[List[str]] = Body(None),
    context_limit: int = Body(5, embed=True),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """为RAG（检索增强生成）获取上下文信息"""
    try:
        if not query or len(query.strip()) == 0:
            return ApiResponse.error_response(
                error="查询内容为空",
                message="请输入查询内容",
                status_code=400
            )
        
        service = EmbeddingService(db)
        context = service.get_context_for_rag(
            query=query,
            user_id=int(current_user["user_id"]),
            record_ids=record_ids,
            time_range=time_range,
            tags=tags,
            context_limit=context_limit
        )
        
        return ApiResponse.success_response(
            data=context,
            message="RAG上下文获取成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="RAG上下文获取失败",
            status_code=500
        )

@router.get("/embedding/stats", summary="获取嵌入统计", tags=["嵌入服务"])
async def get_embedding_stats(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取嵌入向量处理统计信息"""
    try:
        service = EmbeddingService(db)
        stats = service.get_embedding_stats(int(current_user["user_id"]))
        
        return ApiResponse.success_response(
            data=stats,
            message="统计信息获取成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="统计信息获取失败",
            status_code=500
        )

@router.get("/embedding/model/info", summary="获取模型信息", tags=["嵌入服务"])
async def get_model_info():
    """获取当前使用的嵌入模型信息"""
    return ApiResponse.success_response(
        data={
            "model_name": "all-MiniLM-L6-v2",
            "vector_dimension": 384,
            "model_type": "sentence_transformer",
            "description": "轻量级句子嵌入模型，支持中英文"
        },
        message="模型信息获取成功"
    )

@router.get("/embedding/search/suggestions", summary="获取搜索建议", tags=["检索服务"])
async def get_search_suggestions(
    query: str = Query(..., description="搜索查询"),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取搜索建议和自动补全"""
    try:
        if not query or len(query.strip()) == 0:
            return ApiResponse.error_response(
                error="查询内容为空",
                message="请输入搜索查询",
                status_code=400
            )
        
        service = EmbeddingService(db)
        
        # 基于用户的历史记录和内容生成建议
        suggestions = []
        
        # 添加基于查询的扩展建议
        if len(query) > 2:
            # 这里可以集成更复杂的建议算法
            suggestions.extend([
                f"{query} 学习",
                f"{query} 笔记",
                f"{query} 总结"
            ])
        
        # 添加通用建议
        suggestions.extend([
            "最近记录",
            "重要笔记",
            "待处理内容"
        ])
        
        return ApiResponse.success_response(
            data={
                "query": query,
                "suggestions": suggestions[:10]  # 限制建议数量
            },
            message="搜索建议获取成功"
        )
        
    except Exception as e:
        return ApiResponse.error_response(
            error=str(e),
            message="搜索建议获取失败",
            status_code=500
        )