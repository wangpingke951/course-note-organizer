
import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse } from 'axios'
import { ApiResponse, NoteRecord } from '@/types'
import { messageError, messageSuccess, messageWarning } from '@/utils/antdStatic'

class ApiService {
  private instance: AxiosInstance

  constructor() {
    this.instance = axios.create({
      baseURL: 'http://localhost:8000/api/v1',
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    })

    this.setupInterceptors()
  }

  private setupInterceptors() {
    // 请求拦截器
    this.instance.interceptors.request.use(
      (config) => {
        // 添加认证令牌
        const token = localStorage.getItem('auth_token')
        if (token) {
          config.headers.Authorization = `Bearer ${token}`
        }
        
        // 添加请求时间戳
        config.headers['X-Request-Timestamp'] = Date.now()
        
        return config
      },
      (error) => {
        return Promise.reject(error)
      }
    )

    // 响应拦截器
    this.instance.interceptors.response.use(
      (response: AxiosResponse<ApiResponse>) => {
        const { data } = response
        
        // 处理业务逻辑错误 - 后端返回 success 字段
        if (data.success === false) {
          messageError(data.message || '请求失败')
          return Promise.reject(new Error(data.message))
        }
        
        return response
      },
      (error) => {
        this.handleError(error)
        return Promise.reject(error)
      }
    )
  }

  private handleError(error: any) {
    if (error.response) {
      // 服务器返回错误状态码
      const { status, data } = error.response
      
      switch (status) {
        case 400:
          messageError(data?.message || '请求参数错误')
          break
        case 401:
          this.handleUnauthorized()
          break
        case 403:
          messageError('访问被拒绝')
          break
        case 404:
          messageError('请求的资源不存在')
          break
        case 500:
          messageError('服务器内部错误')
          break
        case 502:
          messageError('网关错误')
          break
        case 503:
          messageError('服务不可用')
          break
        default:
          messageError(data?.message || `请求失败 (${status})`)
      }
    } else if (error.request) {
      // 请求已发出但没有收到响应
      messageError('网络连接错误，请检查网络连接')
    } else {
      // 请求配置错误
      messageError('请求配置错误')
    }
  }

  private handleUnauthorized() {
    // 清除本地存储的认证信息
    localStorage.removeItem('auth_token')
    localStorage.removeItem('user_info')
    
    // 显示错误提示
    messageError('登录已过期，请刷新页面')
  }

  // 通用请求方法
  public async request<T = any>(config: AxiosRequestConfig): Promise<T> {
    try {
      const response = await this.instance.request<ApiResponse<T>>(config)
      return response.data.data
    } catch (error) {
      throw error
    }
  }

  // GET请求
  public async get<T = any>(url: string, params?: Record<string, any>): Promise<T> {
    return this.request<T>({
      method: 'GET',
      url,
      params,
    })
  }

  // POST请求
  public async post<T = any>(url: string, data?: any): Promise<T> {
    return this.request<T>({
      method: 'POST',
      url,
      data,
    })
  }

  // PUT请求
  public async put<T = any>(url: string, data?: any): Promise<T> {
    return this.request<T>({
      method: 'PUT',
      url,
      data,
    })
  }

  // PATCH请求
  public async patch<T = any>(url: string, data?: any): Promise<T> {
    return this.request<T>({
      method: 'PATCH',
      url,
      data,
    })
  }

  // DELETE请求
  public async delete<T = any>(url: string, params?: Record<string, any>): Promise<T> {
    return this.request<T>({
      method: 'DELETE',
      url,
      params,
    })
  }

  // 文件上传
  public async upload<T = any>(url: string, file: File, onProgress?: (progress: number) => void): Promise<T> {
    const formData = new FormData()
    formData.append('file', file)

    return this.request<T>({
      method: 'POST',
      url,
      data: formData,
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress: (progressEvent: any) => {
        if (onProgress && progressEvent.total) {
          const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total)
          onProgress(progress)
        }
      },
    })
  }

  // 流式请求（用于AI组织）
  public async stream<T = any>(url: string, data?: any, onChunk?: (chunk: T) => void): Promise<void> {
    try {
      const response = await fetch(`${this.instance.defaults.baseURL}${url}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          // 'Authorization': `Bearer ${localStorage.getItem('auth_token')}`,
        },
        body: JSON.stringify(data),
      })

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }

      const reader = response.body?.getReader()
      if (!reader) {
        throw new Error('无法读取响应流')
      }

      const decoder = new TextDecoder()
      
      while (true) {
        const { done, value } = await reader.read()
        
        if (done) {
          break
        }

        const chunk = decoder.decode(value)
        const lines = chunk.split('\n')
        
        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6))
              if (onChunk) {
                onChunk(data)
              }
            } catch (error) {
              console.warn('解析流数据失败:', error)
            }
          }
        }
      }
    } catch (error) {
      this.handleError(error)
      throw error
    }
  }

  // 检查API连接状态
  public async checkConnection(): Promise<boolean> {
    try {
      await this.get('/health')
      return true
    } catch (error) {
      return false
    }
  }

  // ===== 记录管理API =====

  // 获取记录列表
  public async getRecords(params?: {
    page?: number
    pageSize?: number
    search?: string
    sourceType?: string
    startDate?: string
    endDate?: string
  }): Promise<{
    records: NoteRecord[]
    total: number
    page: number
    pageSize: number
  }> {
    return this.get('/records', params)
  }

  // 创建记录
  public async createRecord(data: {
    source_type: string
    content: string
    summary?: string
    tags?: string[]
    metadata?: { [key: string]: any }
  }): Promise<NoteRecord> {
    return this.post('/records', data)
  }

  // 更新记录
  public async updateRecord(id: number, data: {
    source_type?: string
    content?: string
    summary?: string
    tags?: string[]
    metadata?: { [key: string]: any }
  }): Promise<NoteRecord> {
    return this.put(`/records/${id}`, data)
  }

  // 删除记录
  public async deleteRecord(id: number): Promise<void> {
    return this.delete(`/records/${id}`)
  }

  // 获取记录详情
  public async getRecordById(id: number): Promise<NoteRecord> {
    return this.get(`/records/${id}`)
  }

  // ===== 笔记管理API =====

  // 获取笔记列表
  public async getNotes(params?: {
    page?: number
    pageSize?: number
    search?: string
    tags?: string[]
  }): Promise<{
    notes: any[]
    total: number
    page: number
    pageSize: number
  }> {
    return this.get('/notes', params)
  }

  // 创建笔记
  public async createNote(data: {
    title: string
    content: string
    category?: string
    tags?: string[]
  }): Promise<any> {
    return this.post('/notes', data)
  }

  // 更新笔记
  public async updateNote(id: number, data: {
    title?: string
    content?: string
    category?: string
    tags?: string[]
  }): Promise<any> {
    return this.put(`/notes/${id}`, data)
  }

  // 删除笔记
  public async deleteNote(id: number): Promise<void> {
    return this.delete(`/notes/${id}`)
  }

  // 获取笔记详情
  public async getNoteById(id: number): Promise<any> {
    return this.get(`/notes/${id}`)
  }

  // ===== AI服务API =====

  // 解析内容
  public async parseContent(data: {
    content: string | File | Blob
    source_type: string
    metadata?: Record<string, any>
  }): Promise<{
    title: string
    content: string
    summary: string
    tags: string[]
    metadata: Record<string, any>
  }> {
    // 处理文件上传
    if (data.content instanceof File || data.content instanceof Blob) {
      const formData = new FormData()

      if (data.source_type === 'image') {
        // 图片 → /parse/screenshot，字段名 image
        formData.append('image', data.content)
      } else {
        // 文档文件 → /parse/file，字段名 file
        formData.append('file', data.content)
      }

      formData.append('source_type', data.source_type)
      if (data.metadata) {
        formData.append('metadata', JSON.stringify(data.metadata))
      }

      const endpoint = data.source_type === 'image' ? '/parse/screenshot' : '/parse/file'

      return this.instance.post(endpoint, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        timeout: 180000,
      }).then(response => response.data?.data || response.data)
    } else {
      // 处理文本内容
      return this.request({
        method: 'POST',
        url: '/parse/text',
        data,
        timeout: 180000,
      })
    }
  }

  // ===== 标签管理API =====

  // 获取所有标签
  public async getTags(params?: {
    popular?: boolean
    limit?: number
  }): Promise<Array<{ id: number; name: string; color?: string; description?: string }>> {
    return this.get('/tags', params)
  }

  // 创建标签
  public async createTag(data: {
    name: string
    color?: string
    description?: string
  }): Promise<{ id: number; name: string; color?: string; description?: string }> {
    return this.post('/tags', data)
  }

  // 删除标签
  public async deleteTag(id: number): Promise<void> {
    return this.delete(`/tags/${id}`)
  }

  // ===== 导出API =====

  // 导出笔记
  public async exportNote(data: {
    note_id: number
    format?: string
    include_sources?: boolean
  }): Promise<{
    content: string
    filename: string
    format: string
    mime_type: string
  }> {
    return this.post('/export', data)
  }

  // 批量导出笔记
  public async exportNotesBatch(data: {
    note_ids: number[]
    format?: string
  }): Promise<{
    format: string
    files: Array<{ note_id: number; filename: string; content: string; size: number }>
    total_count: number
    total_size: number
  }> {
    return this.post('/export/batch', data)
  }

  // ===== 仪表盘API =====

  // 获取仪表盘数据
  public async getDashboard(): Promise<{
    stats: {
      totalRecords: number
      totalNotes: number
      organizedNotes: number
      aiUsage: number
    }
    recentActivities: Array<{
      id: string
      type: string
      title: string
      action: string
      time: string
    }>
  }> {
    return this.get('/dashboard')
  }

  // 智能整理记录（调用真实AI接口）
  public async organizeRecords(data: {
    record_ids: number[]
    template_name?: string
    instructions?: string
    model_name?: string
    auto_save?: boolean
  }): Promise<{
    content: string
    record_count: number
    template: string
    note?: any
  }> {
    return this.request({
      method: 'POST',
      url: '/ai/organize',
      data,
      timeout: 180000, // AI处理最长3分钟
    })
  }

  // ===== 分类服务 API =====

  // 自动分类文本
  public async classifyText(text: string): Promise<{
    category: string
    confidence: number
    similarities: Record<string, number>
  }> {
    return this.post('/classification/classify', { text })
  }

  // 获取所有可用分类
  public async getCategories(): Promise<{
    categories: Array<{
      key: string
      label: string
      description: string
    }>
  }> {
    return this.get('/classification/categories')
  }
}

export const apiService = new ApiService()
export default apiService