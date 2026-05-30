// 文件工具函数

/**
 * 检查文件类型是否支持
 */
export const isSupportedFileType = (file: File, allowedTypes: string[]): boolean => {
  return allowedTypes.includes(file.type)
}

/**
 * 获取文件大小的人类可读格式
 */
export const formatFileSize = (bytes: number): string => {
  if (bytes === 0) return '0 B'
  
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

/**
 * 获取文件扩展名
 */
export const getFileExtension = (filename: string): string => {
  return filename.slice((filename.lastIndexOf('.') - 1 >>> 0) + 2)
}

/**
 * 验证图片文件
 */
export const validateImageFile = (file: File): { valid: boolean; message?: string } => {
  const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp']
  const maxSize = 10 * 1024 * 1024 // 10MB
  
  if (!isSupportedFileType(file, allowedTypes)) {
    return {
      valid: false,
      message: '请上传支持的图片格式（JPG、PNG、GIF、WebP）'
    }
  }
  
  if (file.size > maxSize) {
    return {
      valid: false,
      message: '图片大小不能超过10MB'
    }
  }
  
  return { valid: true }
}

/**
 * 验证文档文件
 */
export const validateDocumentFile = (file: File): { valid: boolean; message?: string } => {
  const allowedTypes = [
    'application/pdf',
    'application/msword',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'text/plain'
  ]
  const maxSize = 50 * 1024 * 1024 // 50MB
  
  if (!isSupportedFileType(file, allowedTypes)) {
    return {
      valid: false,
      message: '请上传支持的文档格式（PDF、DOC、DOCX、TXT）'
    }
  }
  
  if (file.size > maxSize) {
    return {
      valid: false,
      message: '文档大小不能超过50MB'
    }
  }
  
  return { valid: true }
}

/**
 * 验证音频文件
 */
export const validateAudioFile = (file: File): { valid: boolean; message?: string } => {
  const allowedTypes = ['audio/mpeg', 'audio/wav', 'audio/ogg', 'audio/m4a']
  const maxSize = 100 * 1024 * 1024 // 100MB
  
  if (!isSupportedFileType(file, allowedTypes)) {
    return {
      valid: false,
      message: '请上传支持的音频格式（MP3、WAV、OGG、M4A）'
    }
  }
  
  if (file.size > maxSize) {
    return {
      valid: false,
      message: '音频文件大小不能超过100MB'
    }
  }
  
  return { valid: true }
}

/**
 * 读取文件为DataURL（用于预览）
 */
export const readFileAsDataURL = (file: File): Promise<string> => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(reader.result as string)
    reader.onerror = reject
    reader.readAsDataURL(file)
  })
}

/**
 * 读取文件为文本
 */
export const readFileAsText = (file: File): Promise<string> => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(reader.result as string)
    reader.onerror = reject
    reader.readAsText(file)
  })
}

/**
 * 生成唯一文件名
 */
export const generateUniqueFileName = (originalName: string): string => {
  const timestamp = Date.now()
  const random = Math.random().toString(36).substring(2, 8)
  const extension = getFileExtension(originalName)
  
  return `${timestamp}_${random}.${extension}`
}

/**
 * 下载文件
 */
export const downloadFile = (content: string, filename: string, mimeType: string = 'text/plain') => {
  const blob = new Blob([content], { type: mimeType })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}

/**
 * 从剪贴板读取图片文件（支持 Ctrl+V 粘贴）
 * 返回 File 对象，如果剪贴板中没有图片则返回 null
 */
export const readImageFromClipboard = async (): Promise<File | null> => {
  try {
    const items = await navigator.clipboard.read()
    for (const item of items) {
      for (const type of item.types) {
        if (type.startsWith('image/')) {
          const blob = await item.getType(type)
          // png -> PNG, jpeg -> JPEG, gif -> GIF, webp -> WebP
          const ext = type.split('/')[1] === 'jpeg' ? 'jpg' : type.split('/')[1]
          return new File([blob], `clipboard_${Date.now()}.${ext}`, { type })
        }
      }
    }
  } catch {
    // 降级：某些浏览器不支持 clipboard.read，静默失败
  }
  return null
}

/**
 * 从剪贴板事件中提取图片文件（用于 onPaste 处理器）
 * 返回 File 对象，如果没有图片则返回 null
 */
export const extractImageFromPasteEvent = (e: React.ClipboardEvent): File | null => {
  const items = e.clipboardData?.items
  if (!items) return null

  for (let i = 0; i < items.length; i++) {
    const item = items[i]
    if (item.type.startsWith('image/')) {
      const blob = item.getAsFile()
      if (blob) {
        // 确保有合适的文件名和类型
        const ext = item.type.split('/')[1] === 'jpeg' ? 'jpg' : item.type.split('/')[1]
        return new File([blob], `clipboard_${Date.now()}.${ext}`, { type: item.type })
      }
    }
  }
  return null
}

/**
 * 将剪贴板图片转为 base64 DataURL（用于 Markdown 插入）
 */
export const pasteEventImageToDataUrl = (e: React.ClipboardEvent): Promise<string | null> => {
  const items = e.clipboardData?.items
  if (!items) return Promise.resolve(null)

  for (let i = 0; i < items.length; i++) {
    const item = items[i]
    if (item.type.startsWith('image/')) {
      const blob = item.getAsFile()
      if (blob) {
        return new Promise((resolve) => {
          const reader = new FileReader()
          reader.onload = () => resolve(reader.result as string)
          reader.onerror = () => resolve(null)
          reader.readAsDataURL(blob)
        })
      }
    }
  }
  return Promise.resolve(null)
}

/**
 * 复制文本到剪贴板
 */
export const copyToClipboard = async (text: string): Promise<boolean> => {
  try {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text)
      return true
    } else {
      // 降级方案
      const textArea = document.createElement('textarea')
      textArea.value = text
      textArea.style.position = 'fixed'
      textArea.style.left = '-999999px'
      textArea.style.top = '-999999px'
      document.body.appendChild(textArea)
      textArea.focus()
      textArea.select()
      const result = document.execCommand('copy')
      document.body.removeChild(textArea)
      return result
    }
  } catch (error) {
    console.error('复制到剪贴板失败:', error)
    return false
  }
}

/**
 * 从URL提取域名
 */
export const extractDomain = (url: string): string => {
  try {
    const domain = new URL(url).hostname
    return domain.replace('www.', '')
  } catch (error) {
    return url
  }
}

/**
 * 验证URL格式
 */
export const isValidUrl = (url: string): boolean => {
  try {
    new URL(url)
    return true
  } catch (error) {
    return false
  }
}

/**
 * 防抖函数
 */
export const debounce = <T extends (...args: any[]) => any>(
  func: T,
  wait: number
): ((...args: Parameters<T>) => void) => {
  let timeout: NodeJS.Timeout
  return (...args: Parameters<T>) => {
    clearTimeout(timeout)
    timeout = setTimeout(() => func(...args), wait)
  }
}

/**
 * 节流函数
 */
export const throttle = <T extends (...args: any[]) => any>(
  func: T,
  limit: number
): ((...args: Parameters<T>) => void) => {
  let inThrottle: boolean
  return (...args: Parameters<T>) => {
    if (!inThrottle) {
      func(...args)
      inThrottle = true
      setTimeout(() => (inThrottle = false), limit)
    }
  }
}