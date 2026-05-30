# 数据库架构文档

## 概述

本文档描述了课程笔记自动整理系统的数据库架构设计。系统使用SQLite作为主要数据库，采用关系型数据库设计模式，支持用户管理、记录管理、笔记管理等功能。

## 数据库表结构

### 1. users - 用户表

| 字段名 | 类型 | 约束 | 描述 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY | 用户ID |
| username | VARCHAR(50) | UNIQUE, NOT NULL | 用户名 |
| email | VARCHAR(100) | UNIQUE, NOT NULL | 邮箱地址 |
| hashed_password | VARCHAR(255) | NOT NULL | 密码哈希 |
| is_active | BOOLEAN | DEFAULT TRUE | 是否激活 |
| is_admin | BOOLEAN | DEFAULT FALSE | 是否管理员 |
| preferences | JSON | DEFAULT '{}' | 用户偏好设置 |
| created_at | DATETIME | NOT NULL | 创建时间 |
| updated_at | DATETIME | NOT NULL | 更新时间 |

**索引：**
- username (唯一索引)
- email (唯一索引)

### 2. records - 记录表（碎片化笔记）

| 字段名 | 类型 | 约束 | 描述 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY | 记录ID |
| user_id | INTEGER | FOREIGN KEY | 用户ID |
| source_type | VARCHAR(20) | NOT NULL | 来源类型 |
| content | TEXT | NOT NULL | 原始内容 |
| processed_content | TEXT | NULL | 处理后的内容 |
| summary | VARCHAR(200) | NULL | 自动生成的摘要 |
| tags | JSON | DEFAULT '[]' | 自动生成的标签 |
| metadata | JSON | DEFAULT '{}' | 元数据 |
| embedding_id | VARCHAR(100) | NULL | 向量嵌入ID |
| created_at | DATETIME | NOT NULL | 创建时间 |
| updated_at | DATETIME | NOT NULL | 更新时间 |

**来源类型 (source_type)：**
- `screenshot` - 截图OCR
- `url` - URL解析
- `file` - 文件解析
- `voice` - 语音转录

**索引：**
- user_id (外键索引)
- source_type (普通索引)
- created_at (普通索引)

### 3. notes - 笔记表（整理后的笔记）

| 字段名 | 类型 | 约束 | 描述 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY | 笔记ID |
| user_id | INTEGER | FOREIGN KEY | 用户ID |
| title | VARCHAR(200) | NOT NULL | 笔记标题 |
| content | TEXT | NOT NULL | Markdown格式内容 |
| tags | JSON | DEFAULT '[]' | 标签 |
| category | VARCHAR(50) | NULL | 笔记分类 |
| is_template | BOOLEAN | DEFAULT FALSE | 是否为模板 |
| template_schema | JSON | NULL | 模板结构定义 |
| created_at | DATETIME | NOT NULL | 创建时间 |
| updated_at | DATETIME | NOT NULL | 更新时间 |

**索引：**
- user_id (外键索引)
- title (普通索引)
- category (普通索引)
- created_at (普通索引)

### 4. note_records - 笔记-记录关联表

| 字段名 | 类型 | 约束 | 描述 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY | 关联ID |
| note_id | INTEGER | FOREIGN KEY | 笔记ID |
| record_id | INTEGER | FOREIGN KEY | 记录ID |
| citation_info | JSON | NULL | 引用信息 |
| created_at | DATETIME | NOT NULL | 创建时间 |
| updated_at | DATETIME | NOT NULL | 更新时间 |

**索引：**
- note_id + record_id (复合唯一索引)
- note_id (外键索引)
- record_id (外键索引)

### 5. tags - 标签表

| 字段名 | 类型 | 约束 | 描述 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY | 标签ID |
| name | VARCHAR(50) | UNIQUE, NOT NULL | 标签名称 |
| color | VARCHAR(7) | NULL | 标签颜色 |
| description | VARCHAR(200) | NULL | 标签描述 |
| created_at | DATETIME | NOT NULL | 创建时间 |
| updated_at | DATETIME | NOT NULL | 更新时间 |

**索引：**
- name (唯一索引)

### 6. record_tags - 记录-标签关联表

| 字段名 | 类型 | 约束 | 描述 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY | 关联ID |
| record_id | INTEGER | FOREIGN KEY | 记录ID |
| tag_id | INTEGER | FOREIGN KEY | 标签ID |
| created_at | DATETIME | NOT NULL | 创建时间 |
| updated_at | DATETIME | NOT NULL | 更新时间 |

**索引：**
- record_id + tag_id (复合唯一索引)
- record_id (外键索引)
- tag_id (外键索引)

### 7. note_tags - 笔记-标签关联表

| 字段名 | 类型 | 约束 | 描述 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY | 关联ID |
| note_id | INTEGER | FOREIGN KEY | 笔记ID |
| tag_id | INTEGER | FOREIGN KEY | 标签ID |
| created_at | DATETIME | NOT NULL | 创建时间 |
| updated_at | DATETIME | NOT NULL | 更新时间 |

**索引：**
- note_id + tag_id (复合唯一索引)
- note_id (外键索引)
- tag_id (外键索引)

### 8. sync_history - 同步历史表

| 字段名 | 类型 | 约束 | 描述 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY | 历史ID |
| sync_type | VARCHAR(20) | NOT NULL | 同步类型 |
| action | VARCHAR(20) | NOT NULL | 操作类型 |
| status | VARCHAR(20) | NOT NULL | 状态 |
| details | JSON | NULL | 同步详情 |
| file_count | INTEGER | DEFAULT 0 | 文件数量 |
| total_size | INTEGER | DEFAULT 0 | 总大小 |
| error_message | TEXT | NULL | 错误信息 |
| created_at | DATETIME | NOT NULL | 创建时间 |
| updated_at | DATETIME | NOT NULL | 更新时间 |

**同步类型 (sync_type)：**
- `git` - Git同步
- `webdav` - WebDAV同步
- `export` - 导出操作

**操作类型 (action)：**
- `push` - 推送
- `pull` - 拉取
- `upload` - 上传
- `download` - 下载

**状态 (status)：**
- `success` - 成功
- `failed` - 失败
- `partial` - 部分成功

**索引：**
- sync_type (普通索引)
- status (普通索引)
- created_at (普通索引)

### 9. ai_processing_logs - AI处理日志表

| 字段名 | 类型 | 约束 | 描述 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY | 日志ID |
| model_type | VARCHAR(50) | NOT NULL | 模型类型 |
| model_name | VARCHAR(100) | NOT NULL | 模型名称 |
| input_data | TEXT | NULL | 输入数据 |
| output_data | TEXT | NULL | 输出数据 |
| processing_time | INTEGER | NULL | 处理时间(ms) |
| success | BOOLEAN | DEFAULT TRUE | 是否成功 |
| error_message | TEXT | NULL | 错误信息 |
| metadata | JSON | NULL | 额外元数据 |
| created_at | DATETIME | NOT NULL | 创建时间 |
| updated_at | DATETIME | NOT NULL | 更新时间 |

**模型类型 (model_type)：**
- `embedding` - 文本嵌入
- `classification` - 文本分类
- `generation` - 文本生成

**索引：**
- model_type (普通索引)
- success (普通索引)
- created_at (普通索引)

## 关系图

```
users (1) ←→ (N) records
users (1) ←→ (N) notes
records (N) ←→ (N) notes (通过 note_records)
records (N) ←→ (N) tags (通过 record_tags)
notes (N) ←→ (N) tags (通过 note_tags)
```

## 数据流说明

### 1. 记录创建流程
1. 用户通过多种方式（截图、URL、文件、语音）创建记录
2. 系统自动生成摘要和标签
3. 记录内容被向量化并存储到向量数据库
4. 记录元数据存储到关系数据库

### 2. 笔记整理流程
1. 用户选择多个记录进行整理
2. 系统通过RAG检索相关记录作为上下文
3. LLM根据模板生成结构化笔记
4. 建立笔记与原始记录的关联关系

### 3. 同步流程
1. 用户触发同步操作
2. 系统记录同步历史
3. 根据配置执行Git或WebDAV同步
4. 更新同步状态和统计信息

## 性能优化

### 索引策略
- 所有外键字段都建立索引
- 常用查询字段（如created_at、source_type等）建立索引
- 复合索引用于多条件查询

### 数据分区
- 按时间分区：历史数据可归档
- 按用户分区：支持多租户

### 缓存策略
- 热门标签缓存
- 用户偏好缓存
- 统计信息缓存

## 安全考虑

### 数据加密
- 用户密码使用bcrypt哈希
- 敏感配置信息加密存储

### 访问控制
- 基于用户ID的数据隔离
- API级别的权限验证

### 审计日志
- 所有数据操作记录日志
- AI处理过程可追溯

## 迁移策略

### 版本管理
- 使用Alembic进行数据库迁移
- 每个版本都有对应的回滚脚本

### 数据备份
- 定期自动备份数据库
- 支持增量备份和全量备份

## 扩展性设计

### 水平扩展
- 支持分库分表
- 读写分离支持

### 功能扩展
- 插件式架构支持新功能
- 可配置的数据处理管道