"""使用 bert-base-chinese 进行零样本文本分类

通过 BERT 嵌入 + 余弦相似度，将输入文本匹配到预定义的笔记分类。
模型使用模块级单例懒加载，避免每个请求重载 411MB 模型。
"""

import logging
import threading
from typing import Dict, Any, Optional

import torch
import torch.nn.functional as F
from transformers import AutoTokenizer, AutoModel

from core.config import settings

logger = logging.getLogger(__name__)

# 模块级单例（懒加载）
_model: Optional[AutoModel] = None
_tokenizer: Optional[AutoTokenizer] = None
_device: Optional[torch.device] = None
_category_embeddings: Optional[Dict[str, torch.Tensor]] = None
_lock = threading.Lock()

# 预定义分类及其关键词描述（用于计算参考嵌入）
CATEGORY_DESCRIPTIONS: Dict[str, str] = {
    "study_notes": "学习笔记 课程学习 知识整理 课堂记录 教材归纳 复习总结 知识点 课本 教案",
    "algorithm_summary": "算法总结 算法原理 代码实现 复杂度分析 数据结构 编程 优化 排序 搜索",
    "concept_notes": "概念笔记 核心概念 定义解释 理论说明 知识框架 基本原理 概念辨析 定义",
    "meeting_minutes": "会议纪要 会议记录 讨论要点 行动安排 会议决策 议程 参会人员 讨论 决议",
    "weekly_report": "周报 工作总结 计划安排 进度汇报 工作成果 下周计划 完成情况 汇报",
    "research_paper": "研究论文 学术研究 实验分析 文献综述 研究方法 数据分析 参考文献 论文",
    "default": "通用整理 综合内容 日常记录 信息汇总 笔记整理 杂记 备忘录 个人记录",
}

CATEGORY_LABEL_MAP: Dict[str, str] = {
    "study_notes": "学习笔记",
    "algorithm_summary": "算法总结",
    "concept_notes": "概念笔记",
    "meeting_minutes": "会议纪要",
    "weekly_report": "周报",
    "research_paper": "研究论文",
    "default": "通用整理",
}


def _ensure_model() -> bool:
    """懒加载 BERT 模型（线程安全）"""
    global _model, _tokenizer, _device, _category_embeddings
    if _model is not None:
        return True

    with _lock:
        if _model is not None:
            return True

        try:
            _device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            logger.info(f"正在加载 BERT 模型到设备: {_device}")

            _tokenizer = AutoTokenizer.from_pretrained(settings.BERT_MODEL_PATH)
            _model = AutoModel.from_pretrained(
                settings.BERT_MODEL_PATH,
                torch_dtype=torch.float16 if _device.type == "cuda" else torch.float32,
            ).to(_device)
            _model.eval()

            logger.info("BERT 模型加载成功，正在计算分类参考嵌入...")
            _category_embeddings = _compute_all_category_embeddings()
            logger.info(f"已为 {len(_category_embeddings)} 个分类计算参考嵌入")
            return True

        except Exception as e:
            logger.error(f"加载 BERT 模型失败: {str(e)}")
            _model = None
            _tokenizer = None
            _device = None
            _category_embeddings = None
            return False


def _mean_pooling(model_output, attention_mask: torch.Tensor) -> torch.Tensor:
    """对最后一个隐藏层进行均值池化，获得句子级嵌入"""
    token_embeddings = model_output.last_hidden_state
    input_mask_expanded = attention_mask.unsqueeze(-1).expand(token_embeddings.size()).float()
    sum_embeddings = torch.sum(token_embeddings * input_mask_expanded, dim=1)
    sum_mask = torch.clamp(input_mask_expanded.sum(dim=1), min=1e-9)
    return sum_embeddings / sum_mask


def _encode_text(text: str) -> Optional[torch.Tensor]:
    """将文本编码为 L2 归一化的 BERT 嵌入向量 (768维)"""
    if _model is None or _tokenizer is None:
        return None

    inputs = _tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        max_length=512,
        padding=True,
    ).to(_device)

    with torch.no_grad():
        outputs = _model(**inputs)

    embedding = _mean_pooling(outputs, inputs["attention_mask"])
    embedding = F.normalize(embedding, p=2, dim=1)
    return embedding.squeeze(0)


def _compute_all_category_embeddings() -> Dict[str, torch.Tensor]:
    """预计算所有分类的参考嵌入"""
    embeddings = {}
    for cat_key, description in CATEGORY_DESCRIPTIONS.items():
        emb = _encode_text(description)
        if emb is not None:
            embeddings[cat_key] = emb
    return embeddings


class ClassificationService:
    """使用 BERT 嵌入相似度进行文本分类"""

    def classify(self, text: str) -> Optional[Dict[str, Any]]:
        """对文本进行分类，返回最佳匹配分类及置信度

        Returns:
            dict 包含 category, confidence, similarities
            模型未就绪时返回 None
        """
        if not text or not text.strip():
            return None

        if _model is None:
            if not _ensure_model():
                logger.warning("BERT 模型未就绪，跳过分类")
                return None

        try:
            input_embedding = _encode_text(text.strip())
            if input_embedding is None or _category_embeddings is None:
                return None

            best_category = "default"
            best_score = -1.0
            all_scores: Dict[str, float] = {}

            for cat_key, cat_embedding in _category_embeddings.items():
                score = float(torch.dot(input_embedding, cat_embedding).item())
                all_scores[cat_key] = round(score, 4)
                if score > best_score:
                    best_score = score
                    best_category = cat_key

            logger.info(
                "分类结果: %s (置信度: %.4f)",
                CATEGORY_LABEL_MAP.get(best_category, best_category),
                best_score,
            )

            return {
                "category": best_category,
                "confidence": round(best_score, 4),
                "similarities": all_scores,
            }

        except Exception as e:
            logger.error(f"分类过程失败: {str(e)}")
            return None
