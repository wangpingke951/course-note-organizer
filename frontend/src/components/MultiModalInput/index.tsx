
import React, { useState, useRef, useCallback, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Card,
  Button,
  Input,
  Upload,
  message,
  Space,
  Progress,
  Modal,
  Tabs,
  Alert,
  Spin
} from 'antd'
import {
  PlusOutlined,
  UploadOutlined,
  FileTextOutlined,
  LinkOutlined,
  PictureOutlined,
  AudioOutlined,
  FileOutlined,
  CloseOutlined,
  LoadingOutlined,
  CameraOutlined,
  CopyOutlined
} from '@ant-design/icons'
import type { UploadFile, UploadProps } from 'antd/es/upload/interface'
import apiService from '@/services/api'
import { readImageFromClipboard } from '@/utils/fileUtils'

const { TextArea } = Input

interface MultiModalInputProps {
  onRecordCreated?: (record: any) => void
  visible?: boolean
  onClose?: () => void
  initialTab?: string
}

const MultiModalInput: React.FC<MultiModalInputProps> = ({
  visible = false,
  onClose,
  initialTab
}) => {
  const [activeTab, setActiveTab] = useState(initialTab || 'text')
  const [parsing, setParsing] = useState(false)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [fileList, setFileList] = useState<UploadFile[]>([])
  const [textContent, setTextContent] = useState('')
  const [urlContent, setUrlContent] = useState('')
  const [audioFile, setAudioFile] = useState<File | null>(null)
  const [dragOver, setDragOver] = useState(false)

  const navigate = useNavigate()

  const fileInputRef = useRef<HTMLInputElement>(null)
  const audioInputRef = useRef<HTMLInputElement>(null)

  // 当 modal 打开时，同步 initialTab
  useEffect(() => {
    if (visible && initialTab) {
      setActiveTab(initialTab)
    }
  }, [visible, initialTab])

  // 支持的图片格式
  const imageTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp']
  
  // 支持的文件格式
  const fileTypes = [
    'application/pdf',
    'application/msword',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'text/plain'
  ]

  // 支持的音频格式
  const audioTypes = ['audio/mpeg', 'audio/wav', 'audio/ogg', 'audio/m4a']

  const handleTextParse = async () => {
    if (!textContent.trim()) {
      message.warning('请输入文本内容')
      return
    }

    setParsing(true)
    try {
      const result = await apiService.parseContent({
        content: textContent,
        source_type: 'text',
        metadata: {
          language: 'zh-CN',
          extractKeywords: true,
          generateSummary: true
        }
      })
      
      navigate('/note-editor', { state: { title: result.title, content: result.content, summary: result.summary, tags: result.tags } })
      message.success('文本解析成功')
    } catch (error) {
      message.error('文本解析失败')
      console.error('Text parse error:', error)
    } finally {
      setParsing(false)
    }
  }

  const handleUrlParse = async () => {
    if (!urlContent.trim()) {
      message.warning('请输入URL地址')
      return
    }

    // 简单的URL验证
    const urlRegex = /^(https?:\/\/)?([\da-z.-]+)\.([a-z.]{2,6})([\/\w .-]*)*\/?$/
    if (!urlRegex.test(urlContent)) {
      message.warning('请输入有效的URL地址')
      return
    }

    setParsing(true)
    try {
      const result = await apiService.parseContent({
        content: urlContent,
        source_type: 'url',
        metadata: {
          extractTitle: true,
          extractContent: true,
          extractMetadata: true
        }
      })
      
      navigate('/note-editor', { state: { title: result.title, content: result.content, summary: result.summary, tags: result.tags } })
      message.success('URL解析成功')
    } catch (error) {
      message.error('URL解析失败')
      console.error('URL parse error:', error)
    } finally {
      setParsing(false)
    }
  }

  const handleFileUpload: UploadProps['onChange'] = async (info) => {
    const { file } = info
    
    if (file.status === 'uploading') {
      setUploadProgress(file.percent || 0)
      return
    }

    if (file.status === 'done') {
      setUploadProgress(100)
      
      try {
        if (!file.originFileObj) {
          throw new Error('文件对象不存在')
        }
        
        const result = await apiService.parseContent({
          content: file.originFileObj,
          source_type: 'file',
          metadata: {
            extractText: true,
            preserveFormatting: true
          }
        })
        
        navigate('/note-editor', { state: { title: result.title, content: result.content, summary: result.summary, tags: result.tags } })
        message.success('文件解析成功')
      } catch (error) {
        message.error('文件解析失败')
        console.error('File parse error:', error)
      }
    }

    if (file.status === 'error') {
      message.error('文件上传失败')
      setUploadProgress(0)
    }
  }

  const handleImageUpload = async (file: File) => {
    if (!imageTypes.includes(file.type)) {
      message.error('请上传支持的图片格式（JPG、PNG、GIF、WebP）')
      return
    }

    setParsing(true)
    try {
      const result = await apiService.parseContent({
        content: file,
        source_type: 'image',
        metadata: {
          performOCR: true,
          extractText: true,
          language: 'chi_sim+eng'
        }
      })
      
      navigate('/note-editor', { state: { title: result.title, content: result.content, summary: result.summary, tags: result.tags } })
      message.success('图片解析成功')
    } catch (error) {
      message.error('图片解析失败')
      console.error('Image parse error:', error)
    } finally {
      setParsing(false)
    }
  }

  const handleAudioUpload = async (file: File) => {
    if (!audioTypes.includes(file.type)) {
      message.error('请上传支持的音频格式（MP3、WAV、OGG、M4A）')
      return
    }

    setParsing(true)
    setAudioFile(file)
    try {
      const formData = new FormData()
      formData.append('audio', file)
      formData.append('metadata', JSON.stringify({
        language: 'zh-CN',
        transcribeAudio: true
      }))

      const result = await apiService.request({
        method: 'POST',
        url: '/parse/voice',
        data: formData,
        headers: { 'Content-Type': 'multipart/form-data' },
        timeout: 180000,
      })

      navigate('/note-editor', { state: { title: result.title, content: result.content, summary: result.summary, tags: result.tags } })
      message.success('音频解析成功')
    } catch (error) {
      message.error('音频解析失败')
      console.error('Audio parse error:', error)
    } finally {
      setParsing(false)
    }
  }

  const handleReset = () => {
    setTextContent('')
    setUrlContent('')
    setFileList([])
    setAudioFile(null)
    setUploadProgress(0)

    if (fileInputRef.current) {
      fileInputRef.current.value = ''
    }
    if (audioInputRef.current) {
      audioInputRef.current.value = ''
    }
  }

  // 从剪贴板粘贴图片（图片 tab）
  const handleClipboardPaste = useCallback(async () => {
    try {
      const file = await readImageFromClipboard()
      if (file) {
        message.info('检测到剪贴板图片，正在处理...')
        await handleImageUpload(file)
      } else {
        message.warning('剪贴板中没有检测到图片')
      }
    } catch {
      message.error('无法读取剪贴板，请尝试 Ctrl+V 粘贴')
    }
  }, [])

  // 截图捕获（使用 html2canvas）
  const handleScreenshotCapture = async () => {
    try {
      message.info('正在捕获屏幕...')
      // 动态导入 html2canvas
      const html2canvas = (await import('html2canvas')).default
      const canvas = await html2canvas(document.body, {
        useCORS: true,
        scale: 2,
        backgroundColor: '#ffffff',
      })
      const blob: Blob = await new Promise((resolve, reject) => {
        canvas.toBlob((b) => {
          if (b) resolve(b)
          else reject(new Error('Canvas toBlob 失败'))
        }, 'image/png')
      })
      const file = new File([blob], `screenshot_${Date.now()}.png`, { type: 'image/png' })
      message.success('屏幕捕获成功')
      await handleImageUpload(file)
    } catch (err) {
      console.error('截图失败:', err)
      message.error('截图捕获失败，请检查浏览器权限')
    }
  }

  // 处理图片 tab 的 Ctrl+V 粘贴事件
  const handleImageTabPaste = useCallback(async (e: React.ClipboardEvent) => {
    const items = e.clipboardData?.items
    if (!items) return

    for (let i = 0; i < items.length; i++) {
      if (items[i].type.startsWith('image/')) {
        e.preventDefault()
        e.stopPropagation()
        const blob = items[i].getAsFile()
        if (blob) {
          const ext = items[i].type.split('/')[1] === 'jpeg' ? 'jpg' : items[i].type.split('/')[1]
          const file = new File([blob], `clipboard_${Date.now()}.${ext}`, { type: items[i].type })
          message.info('检测到剪贴板图片，正在处理...')
          await handleImageUpload(file)
        }
        return
      }
    }
  }, [])

  const renderTextInput = () => (
    <div className="space-y-4">
      <TextArea
        value={textContent}
        onChange={(e) => setTextContent(e.target.value)}
        placeholder="请输入文本内容..."
        rows={8}
        className="w-full"
      />
      <Button 
        type="primary" 
        onClick={handleTextParse}
        loading={parsing}
        icon={<FileTextOutlined />}
      >
        解析文本
      </Button>
    </div>
  )

  const renderUrlInput = () => (
    <div className="space-y-4">
      <Input
        value={urlContent}
        onChange={(e) => setUrlContent(e.target.value)}
        placeholder="请输入网页URL..."
        prefix={<LinkOutlined />}
        className="w-full"
      />
      <Button 
        type="primary" 
        onClick={handleUrlParse}
        loading={parsing}
        icon={<LinkOutlined />}
      >
        解析网页
      </Button>
    </div>
  )

  const renderImageInput = () => (
    <div className="space-y-4" onPaste={handleImageTabPaste}>
      <div
        className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
          dragOver
            ? 'border-blue-500 bg-blue-50'
            : 'border-gray-300'
        }`}
        onDragOver={(e) => {
          e.preventDefault()
          e.stopPropagation()
          setDragOver(true)
        }}
        onDragLeave={(e) => {
          e.preventDefault()
          e.stopPropagation()
          setDragOver(false)
        }}
        onDrop={async (e) => {
          e.preventDefault()
          e.stopPropagation()
          setDragOver(false)
          const file = e.dataTransfer.files?.[0]
          if (file) {
            if (file.type.startsWith('image/')) {
              await handleImageUpload(file)
            } else {
              message.warning('请拖入图片文件')
            }
          }
        }}
      >
        <PictureOutlined className="text-4xl text-gray-400 mb-2" />
        <div className="text-gray-500 mb-4">
          拖拽图片到此处，或点击选择文件，也可直接 Ctrl+V 粘贴截图
        </div>
        <input
          ref={fileInputRef}
          type="file"
          accept="image/*"
          onChange={(e) => {
            const file = e.target.files?.[0]
            if (file) {
              handleImageUpload(file)
            }
          }}
          className="hidden"
        />
        <Space size={12}>
          <Button
            icon={<UploadOutlined />}
            onClick={() => fileInputRef.current?.click()}
          >
            选择图片
          </Button>
          <Button
            icon={<CopyOutlined />}
            onClick={handleClipboardPaste}
          >
            从剪贴板粘贴
          </Button>
          <Button
            icon={<CameraOutlined />}
            onClick={handleScreenshotCapture}
            type="primary"
          >
            截图捕获
          </Button>
        </Space>
      </div>
      <div className="text-sm text-gray-500">
        支持格式: JPG, PNG, GIF, WebP | 支持 Ctrl+V 粘贴 | 截图捕获使用 html2canvas
      </div>
    </div>
  )

  const renderFileInput = () => (
    <div className="space-y-4">
      <Upload
        fileList={fileList}
        onChange={handleFileUpload}
        beforeUpload={(file) => {
          if (!fileTypes.includes(file.type)) {
            message.error('请上传支持的文档格式（PDF、DOC、DOCX、TXT）')
            return false
          }
          return true
        }}
        showUploadList={false}
        customRequest={({ file, onProgress, onSuccess }) => {
          // 模拟上传过程
          const interval = setInterval(() => {
            onProgress?.({
              percent: Math.min(100, (uploadProgress + 10))
            })
          }, 200)
          
          setTimeout(() => {
            clearInterval(interval)
            onSuccess?.(file)
          }, 2000)
        }}
      >
        <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center cursor-pointer">
          <FileOutlined className="text-4xl text-gray-400 mb-2" />
          <div className="text-gray-500">
            点击或拖拽文件到此处上传
          </div>
        </div>
      </Upload>
      
      {uploadProgress > 0 && uploadProgress < 100 && (
        <Progress percent={uploadProgress} status="active" />
      )}
      
      <div className="text-sm text-gray-500">
        支持格式: PDF, DOC, DOCX, TXT
      </div>
    </div>
  )

  const renderAudioInput = () => (
    <div className="space-y-4">
      <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center">
        <AudioOutlined className="text-4xl text-gray-400 mb-2" />
        <div className="text-gray-500 mb-4">
          选择音频文件进行语音识别
        </div>
        <input
          ref={audioInputRef}
          type="file"
          accept="audio/*"
          onChange={(e) => {
            const file = e.target.files?.[0]
            if (file) {
              handleAudioUpload(file)
            }
          }}
          className="hidden"
        />
        <Button 
          icon={<UploadOutlined />}
          onClick={() => audioInputRef.current?.click()}
        >
          选择音频
        </Button>
      </div>
      
      {audioFile && (
        <div className="flex items-center justify-between p-3 bg-gray-50 rounded">
          <span className="text-sm">{audioFile.name}</span>
          <Button 
            type="text" 
            icon={<CloseOutlined />} 
            size="small"
            onClick={() => setAudioFile(null)}
          />
        </div>
      )}
      
      <div className="text-sm text-gray-500">
        支持格式: MP3, WAV, OGG, M4A
      </div>
    </div>
  )

  const content = (
    <div className="space-y-6">
      <Alert
        message="多模态输入"
        description="支持文本、URL、图片、文档、音频等多种输入方式，系统会自动解析内容并生成结构化记录。"
        type="info"
        showIcon
      />
      
      <Card>
        <Tabs 
          activeKey={activeTab} 
          onChange={setActiveTab}
          items={[
            {
              key: 'text',
              label: (
                <span>
                  <FileTextOutlined />
                  文本输入
                </span>
              ),
              children: renderTextInput()
            },
            {
              key: 'url',
              label: (
                <span>
                  <LinkOutlined />
                  URL输入
                </span>
              ),
              children: renderUrlInput()
            },
            {
              key: 'image',
              label: (
                <span>
                  <PictureOutlined />
                  图片输入
                </span>
              ),
              children: renderImageInput()
            },
            {
              key: 'file',
              label: (
                <span>
                  <FileOutlined />
                  文档输入
                </span>
              ),
              children: renderFileInput()
            },
            {
              key: 'audio',
              label: (
                <span>
                  <AudioOutlined />
                  音频输入
                </span>
              ),
              children: renderAudioInput()
            }
          ]}
        />
        
        {parsing && (
          <div className="text-center py-8">
            <Spin indicator={<LoadingOutlined style={{ fontSize: 24 }} spin />} />
            <div className="mt-2 text-gray-500">正在解析内容...</div>
          </div>
        )}
      </Card>
      
      <div className="flex justify-end space-x-2">
        <Button onClick={handleReset}>
          重置
        </Button>
        <Button onClick={onClose}>
          关闭
        </Button>
      </div>
    </div>
  )

  if (visible) {
    return (
      <Modal
        title={
          <div className="flex items-center space-x-2">
            <PlusOutlined />
            <span>添加记录 - 多模态输入</span>
          </div>
        }
        open={visible}
        onCancel={onClose}
        footer={null}
        width={800}
        style={{ top: 20 }}
      >
        {content}
      </Modal>
    )
  }

  return null
}

export default MultiModalInput