# 向量数据库集成文档

## 概述

本文档描述了课程笔记自动整理系统中向量数据库的集成方案。系统使用LanceDB作为向量数据库，结合Sentence Transformers模型实现文本嵌入和语义检索功能。

## 技术栈

### 核心组件
- **向量数据库**: LanceDB
- **嵌入模型**: all-MiniLM-L6-v2
- **向量维度**: 384维
- **编程语言**: Python 3.10+

### 依赖包
```python
# 核心依赖
lance
pyarrow
sentence-transformers

# 可选依赖
faiss-cpu  # 替代的向量检索引擎
```

## 架构设计

### 数据流架构

```
文本内容 → 嵌入模型 → 向量数据库 → 语义检索 → 相似结果
    ↓           ↓           ↓           ↓           ↓
关系数据库  向量化处理  向量存储  向量搜索  结果融合
```

### 组件关系

```
+----------------+      +----------------+      +----------------+
|  关系数据库     |      |  向量数据库     |      |  嵌入服务      |
|   (SQLite)     |<---->|   (LanceDB)    |<---->|   (Service)    |
+----------------+      +----------------+      +----------------+
        ↑                       ↑                       ↑
        |                       |                       |
+----------------+      +----------------+      +----------------+
|  记录管理API    |      |  向量检索API    |      |  智能整理API    |
+----------------+      +----------------+      +----------------+
```

## 核心功能

### 1. 文本嵌入

**功能描述**: 将文本内容转换为向量表示

**技术实现**:
```python
# 使用Sentence Transformers模型
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2')
embedding = model.encode("文本内容").tolist()
```

**模型特性**:
- 支持多语言（中文、英文等）
- 轻量级模型，适合本地部署
- 384维向量，平衡精度和性能

### 2. 向量存储

**功能描述**: 将文本向量存储到LanceDB向量数据库

**表结构设计**:
```python
schema = pa.schema([
    pa.field("id", pa.string()),           # 记录ID
    pa.field("user_id", pa.int64()),       # 用户ID
    pa.field("content", pa.string()),      # 文本内容
    pa.field("embedding", pa.list_(pa.float32(), 384)),  # 向量嵌入
    pa.field("source_type", pa.string()),  # 来源类型
    pa.field("created_at", pa.timestamp('s')),  # 创建时间
    pa.field("metadata", pa.string())       # 元数据
])
```

**存储策略**:
- 按用户ID分区存储
- 支持增量更新
- 自动清理旧数据

### 3. 语义检索

**功能描述**: 基于向量相似度搜索相关内容

**检索算法**:
```python
# 使用余弦相似度
results = table.search(query_vector).limit(top_k).to_pandas()
```

**检索特性**:
- 支持多条件过滤（用户ID、来源类型、时间范围）
- 返回相似度分数
- 支持批量检索

### 4. 上下文获取

**功能描述**: 为智能整理提供相关上下文记录

**实现逻辑**:
1. 提取选中记录的关键内容
2. 基于关键内容搜索相似记录
3. 过滤已选中记录
4. 返回上下文记录列表

## API接口

### 嵌入服务API

#### 1. 处理记录嵌入向量
```http
POST /api/v1/embedding/process
Content-Type: application/json

{
    "record_id": 123
}
```

#### 2. 批量处理嵌入向量
```http
POST /api/v1/embedding/process/batch
Content-Type: application/json

{
    "record_ids": [123, 456, 789]
}
```

#### 3. 搜索相似记录
```http
POST /api/v1/embedding/search
Content-Type: application/json

{
    "query": "搜索关键词",
    "top_k": 5,
    "source_type": "screenshot"
}
```

#### 4. 获取整理上下文
```http
POST /api/v1/embedding/context
Content-Type: application/json

{
    "selected_record_ids": [123, 456],
    "context_size": 10
}
```

#### 5. 获取嵌入向量统计
```http
GET /api/v1/embedding/stats
```

#### 6. 清理旧嵌入向量
```http
POST /api/v1/embedding/cleanup
Content-Type: application/json

{
    "days": 365
}
```

## 配置说明

### 环境变量

```bash
# 向量数据库配置
LANCEDB_URI=./data/vector_db

# 嵌入模型配置
EMBEDDING_MODEL=all-MiniLM-L6-v2
EMBEDDING_DIMENSION=384

# 性能配置
BATCH_SIZE=32
MAX_SEQUENCE_LENGTH=256
```

### 模型配置

**all-MiniLM-L6-v2模型特性**:
- **向量维度**: 384
- **最大序列长度**: 256 tokens
- **支持语言**: 多语言（包括中文）
- **模型大小**: ~80MB
- **推理速度**: 快速

### 性能优化

#### 1. 批量处理
```python
# 批量嵌入处理
embeddings = model.encode_batch(texts, batch_size=32)
```

#### 2. 缓存策略
- 模型预加载
- 向量结果缓存
- 查询结果缓存

#### 3. 索引优化
- 向量索引构建
- 分区存储优化
- 查询条件优化

## 部署指南

### 开发环境

1. **安装依赖**:
```bash
pip install lance pyarrow sentence-transformers
```

2. **初始化向量数据库**:
```python
from vector_db.client import VectorDBClient
client = VectorDBClient()  # 自动初始化
```

3. **测试功能**:
```python
# 测试嵌入功能
embedding = client.create_embedding("测试文本")
print(f"向量维度: {len(embedding)}")

# 测试搜索功能
results = client.search_similar("查询文本", user_id=1)
print(f"找到 {len(results)} 个相似结果")
```

### 生产环境

1. **模型部署**:
- 使用GPU加速（可选）
- 模型服务化部署
- 负载均衡配置

2. **数据库优化**:
- 向量数据库集群
- 数据备份策略
- 监控告警配置

3. **性能监控**:
- 嵌入处理耗时
- 搜索响应时间
- 内存使用情况

## 故障排除

### 常见问题

#### 1. 模型加载失败
**问题**: `ModuleNotFoundError: No module named 'sentence_transformers'`
**解决**: 安装sentence-transformers包

#### 2. 向量维度不匹配
**问题**: `ValueError: Expected embedding dimension 384, got 512`
**解决**: 检查模型配置，确保使用正确的模型

#### 3. 内存不足
**问题**: `MemoryError: Unable to allocate array with shape...`
**解决**: 减小批量处理大小，增加系统内存

#### 4. 搜索性能差
**问题**: 搜索响应时间过长
**解决**: 优化索引配置，减少搜索范围

### 性能调优

#### 1. 模型选择
- 轻量级模型：all-MiniLM-L6-v2（推荐）
- 高精度模型：all-mpnet-base-v2
- 多语言模型：paraphrase-multilingual-MiniLM-L12-v2

#### 2. 批量大小优化
```python
# 根据内存调整批量大小
optimal_batch_size = determine_optimal_batch_size()
embeddings = model.encode(texts, batch_size=optimal_batch_size)
```

#### 3. 缓存策略优化
```python
# 使用LRU缓存
from functools import lru_cache

@lru_cache(maxsize=1000)
def get_cached_embedding(text: str) -> List[float]:
    return model.encode(text).tolist()
```

## 扩展性设计

### 模型扩展
支持多种嵌入模型：
- OpenAI Embeddings
- 智谱AI Embeddings
- 本地自定义模型

### 数据库扩展
支持多种向量数据库：
- ChromaDB
- Weaviate
- Pinecone
- Qdrant

### 功能扩展
- 多模态嵌入（图像、音频）
- 实时向量更新
- 分布式向量检索

## 安全考虑

### 数据安全
- 向量数据本地存储
- 用户数据隔离
- 敏感信息过滤

### 访问控制
- API认证授权
- 向量访问权限控制
- 操作日志记录

## 监控指标

### 性能指标
- 嵌入处理时间
- 搜索响应时间
- 内存使用率
- CPU使用率

### 业务指标
- 嵌入处理成功率
- 搜索准确率
- 用户使用频率
- 数据增长趋势

## 版本历史

### v1.0.0 (2024-01-01)
- 初始版本发布
- LanceDB集成
- all-MiniLM-L6-v2模型
- 基础API接口

### v1.1.0 (计划中)
- 多模型支持
- 性能优化
- 监控告警
- 文档完善