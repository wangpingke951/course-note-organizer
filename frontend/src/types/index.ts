// 通用类型定义

export interface ApiResponse<T = any> {
  code: number
  message: string
  data: T
  timestamp: number
}

export interface PaginationParams {
  page: number
  pageSize: number
  total?: number
}

export interface ListResponse<T> {
  items: T[]
  pagination: PaginationParams
}

// 记录相关类型
export interface NoteRecord {
  id: number
  title: string
  content: string
  summary: string
  sourceType: 'text' | 'url' | 'image' | 'file' | 'audio'
  tags: string[]
  metadata?: Record<string, any>
  createdAt: string
  updatedAt: string
}

export interface CreateRecordRequest {
  title: string
  content: string
  summary: string
  sourceType: 'text' | 'url' | 'image' | 'file' | 'audio'
  tags: string[]
  metadata?: Record<string, any>
}

export interface UpdateRecordRequest extends Partial<CreateRecordRequest> {
  id: number
}

// 笔记相关类型
export interface Note {
  id: number
  title: string
  content: string
  template: string
  tags: string[]
  recordIds: number[]
  aiModel: string
  metadata?: { [key: string]: any }
  createdAt: string
  updatedAt: string
}

export interface CreateNoteRequest {
  title: string
  content: string
  template: string
  tags: string[]
  recordIds: number[]
  aiModel: string
  metadata?: { [key: string]: any }
}

export interface UpdateNoteRequest extends Partial<CreateNoteRequest> {
  id: number
}

// AI相关类型
export interface AIModel {
  name: string
  provider: string
  description: string
  maxTokens: number
  supportsStreaming: boolean
  isLocal?: boolean
  apiKeyRequired?: boolean
}

export interface OrganizationRequest {
  recordIds: number[]
  model: string
  template: string
  instructions?: string
  context?: {
    contextRecords: NoteRecord[]
    contextText: string
  }
}

export interface OrganizationResponse {
  content: string
  status: 'thinking' | 'organizing' | 'content' | 'completed' | 'error'
  progress: number
  metadata?: Record<string, any>
}

// 解析相关类型
export interface ParseRequest {
  type: 'text' | 'url' | 'image' | 'file' | 'audio'
  content: string | File
  options?: Record<string, any>
}

export interface ParseResponse {
  title: string
  content: string
  summary: string
  tags: string[]
  metadata: Record<string, any>
}

// 多模态输入解析结果
export interface ParseResult {
  title: string
  content: string
  summary: string
  tags: string[]
  metadata: Record<string, any>
  sourceType: 'text' | 'url' | 'image' | 'file' | 'audio'
  confidence?: number
  extractedData?: {
    entities?: string[]
    keywords?: string[]
    sentiment?: 'positive' | 'negative' | 'neutral'
  }
}

// AI智能整理结果
export interface OrganizeResult {
  title: string
  content: string
  summary: string
  tags: string[]
  metadata: Record<string, any>
  template: string
  recordIds: number[]
  aiModel: string
  processingTime: number
  confidence: number
  structure?: {
    sections: Array<{
      heading: string
      content: string
      level: number
    }>
    wordCount: number
    readability: number
  }
}

// 用户相关类型
export interface User {
  id: number
  username: string
  email: string
  avatar?: string
  preferences: UserPreferences
  createdAt: string
  updatedAt: string
}

export interface UserPreferences {
  darkMode: boolean
  language: string
  fontSize: string
  defaultModel: string
  defaultTemplate: string
  apiKeys: { [key: string]: string }
}

// 统计相关类型
export interface Statistics {
  totalRecords: number
  totalNotes: number
  organizedNotes: number
  aiUsage: number
  storageUsage: number
  recentActivity: Activity[]
}

export interface Activity {
  id: number
  type: 'create_record' | 'create_note' | 'organize_note' | 'export_note'
  title: string
  description: string
  timestamp: string
}

// 模板相关类型
export interface Template {
  name: string
  label: string
  description: string
  schema: TemplateSchema
  example: string
}

export interface TemplateSchema {
  title: string
  summary: string
  sections: TemplateSection[]
}

export interface TemplateSection {
  heading: string
  contentRules: string[]
  required: boolean
}

// 通知相关类型
export interface Notification {
  id: string
  type: 'success' | 'error' | 'warning' | 'info'
  title: string
  message: string
  timestamp: number
  duration?: number
  read?: boolean
}

// 文件相关类型
export interface FileInfo {
  name: string
  size: number
  type: string
  lastModified: number
}

export interface UploadResponse {
  url: string
  filename: string
  size: number
  metadata: Record<string, any>
}

// 错误相关类型
export interface ErrorResponse {
  code: string
  message: string
  details?: Record<string, any>
  timestamp: number
}

export interface ValidationError {
  field: string
  message: string
  code: string
}