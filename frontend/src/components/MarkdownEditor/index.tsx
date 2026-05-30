import React, { useState, useRef, useEffect, useCallback } from 'react'
import { Space, Tooltip, Button, Segmented, Switch } from 'antd'
import {
  BoldOutlined,
  ItalicOutlined,
  OrderedListOutlined,
  UnorderedListOutlined,
  FontSizeOutlined,
  CodeOutlined,
  LinkOutlined,
  PictureOutlined,
  FullscreenOutlined,
  FullscreenExitOutlined,
  EyeOutlined,
  EditOutlined,
  VerticalAlignTopOutlined,
} from '@ant-design/icons'
import ReactMarkdown from 'react-markdown'
import { pasteEventImageToDataUrl, extractImageFromPasteEvent } from '@/utils/fileUtils'

interface MarkdownEditorProps {
  value?: string
  onChange?: (value: string) => void
  readonly?: boolean
  minHeight?: number
  placeholder?: string
}

type Mode = 'edit' | 'preview' | 'split'

const MarkdownEditor: React.FC<MarkdownEditorProps> = ({
  value,
  onChange,
  readonly = false,
  minHeight = 500,
  placeholder = '输入 Markdown 内容...',
}) => {
  const [mode, setMode] = useState<Mode>(readonly ? 'preview' : 'split')
  const [fullscreen, setFullscreen] = useState(false)
  const [syncScroll, setSyncScroll] = useState(false)
  const textareaRef = useRef<HTMLTextAreaElement>(null)
  const previewRef = useRef<HTMLDivElement>(null)
  const containerRef = useRef<HTMLDivElement>(null)
  const content = value || ''

  // 根据容器宽度动态计算字号
  const [fontSize, setFontSize] = useState(15)
  useEffect(() => {
    const updateFontSize = () => {
      if (containerRef.current) {
        const width = containerRef.current.offsetWidth
        // 容器宽度 → 字号映射
        if (width < 500) setFontSize(13)
        else if (width < 700) setFontSize(14)
        else if (width < 1000) setFontSize(15)
        else setFontSize(16)
      }
    }
    updateFontSize()
    const observer = new ResizeObserver(updateFontSize)
    if (containerRef.current) observer.observe(containerRef.current)
    return () => observer.disconnect()
  }, [])

  // 同步滚动
  const handleEditorScroll = useCallback(() => {
    if (!syncScroll || !textareaRef.current || !previewRef.current) return
    const editor = textareaRef.current
    const preview = previewRef.current
    const ratio = editor.scrollTop / (editor.scrollHeight - editor.clientHeight)
    preview.scrollTop = ratio * (preview.scrollHeight - preview.clientHeight)
  }, [syncScroll])

  // 处理剪贴板图片粘贴
  const handlePaste = async (e: React.ClipboardEvent<HTMLTextAreaElement>) => {
    const imageFile = extractImageFromPasteEvent(e)
    if (!imageFile) return

    e.preventDefault()
    e.stopPropagation()

    const dataUrl = await pasteEventImageToDataUrl(e as unknown as React.ClipboardEvent)
    if (dataUrl) {
      insertMarkdown('![image](' + dataUrl + ')')
    }
  }

  const insertMarkdown = (before: string, after: string = '') => {
    if (readonly || !onChange || !textareaRef.current) return
    const ta = textareaRef.current
    const start = ta.selectionStart
    const end = ta.selectionEnd
    const selected = content.substring(start, end)
    const newText = content.substring(0, start) + before + selected + after + content.substring(end)
    onChange(newText)
    requestAnimationFrame(() => {
      ta.focus()
      ta.setSelectionRange(start + before.length, start + before.length + selected.length)
    })
  }

  const toolbar = [
    { icon: <FontSizeOutlined />, title: '标题', action: () => insertMarkdown('## ', '') },
    { icon: <BoldOutlined />, title: '加粗', action: () => insertMarkdown('**', '**') },
    { icon: <ItalicOutlined />, title: '斜体', action: () => insertMarkdown('*', '*') },
    { icon: <UnorderedListOutlined />, title: '无序列表', action: () => insertMarkdown('\n- ', '') },
    { icon: <OrderedListOutlined />, title: '有序列表', action: () => insertMarkdown('\n1. ', '') },
    { icon: <CodeOutlined />, title: '代码', action: () => insertMarkdown('\n```\n', '\n```\n') },
    { icon: <LinkOutlined />, title: '链接', action: () => insertMarkdown('[', '](url)') },
    { icon: <PictureOutlined />, title: '图片', action: () => insertMarkdown('![', '](url)') },
  ]

  const editorHeight = fullscreen ? 'calc(100vh - 110px)' : `${minHeight}px`

  const containerClass = fullscreen
    ? 'fixed inset-0 z-50 bg-white dark:bg-gray-900 flex flex-col'
    : 'flex flex-col'

  return (
    <div ref={containerRef} className={containerClass} style={fullscreen ? { padding: '12px 16px' } : undefined}>
      {/* 工具栏 */}
      <div className="flex items-center justify-between px-3 py-2 border-b border-gray-200 dark:border-gray-600 bg-gray-50 dark:bg-gray-800 rounded-t-lg shrink-0">
        <Space size={4}>
          {!readonly && toolbar.map((item, i) => (
            <Tooltip key={i} title={item.title}>
              <Button
                type="text"
                size="small"
                icon={item.icon}
                onMouseDown={(e) => { e.preventDefault(); item.action() }}
              />
            </Tooltip>
          ))}
        </Space>

        <Space size={8}>
          {mode === 'split' && (
            <span className="flex items-center gap-2 text-xs text-gray-500">
              <VerticalAlignTopOutlined />
              <Switch
                size="small"
                checked={syncScroll}
                onChange={setSyncScroll}
              />
              <span className="hidden sm:inline">同步滚动</span>
            </span>
          )}
          {!readonly && (
            <Segmented
              size="small"
              value={mode}
              onChange={(v) => setMode(v as Mode)}
              options={[
                { value: 'edit', icon: <EditOutlined /> },
                { value: 'split', icon: <span className="text-xs">分</span> },
                { value: 'preview', icon: <EyeOutlined /> },
              ]}
            />
          )}
          <Tooltip title={fullscreen ? '退出全屏' : '全屏'}>
            <Button
              type="text"
              size="small"
              icon={fullscreen ? <FullscreenExitOutlined /> : <FullscreenOutlined />}
              onClick={() => setFullscreen(!fullscreen)}
            />
          </Tooltip>
        </Space>
      </div>

      {/* 编辑/预览区域 */}
      <div className="flex flex-1 min-h-0" style={{ height: editorHeight }}>
        {/* 编辑面板 */}
        {(mode === 'edit' || mode === 'split') && !readonly && (
          <div className={`flex flex-col ${mode === 'split' ? 'w-1/2' : 'w-full'} border-r border-gray-200 dark:border-gray-600 bg-white dark:bg-gray-900`}>
            <div className="px-3 py-1 text-xs text-gray-400 bg-gray-50 dark:bg-gray-800 border-b border-gray-100 dark:border-gray-700 shrink-0">
              Markdown
            </div>
            <textarea
              ref={textareaRef}
              className="flex-1 w-full resize-none border-none outline-none p-4 bg-white dark:bg-gray-900 text-gray-800 dark:text-gray-200 leading-relaxed overflow-auto"
              value={content}
              onChange={(e) => onChange?.(e.target.value)}
              onPaste={handlePaste}
              onScroll={handleEditorScroll}
              placeholder={placeholder}
              style={{ fontSize: `${fontSize}px`, lineHeight: 1.8 }}
            />
          </div>
        )}

        {/* 预览面板 */}
        {(mode === 'preview' || mode === 'split') && (
          <div className={`flex flex-col ${mode === 'split' ? 'w-1/2' : 'w-full'} bg-white dark:bg-gray-900`}>
            <div className="px-3 py-1 text-xs text-gray-400 bg-gray-50 dark:bg-gray-800 border-b border-gray-100 dark:border-gray-700 shrink-0">
              预览
            </div>
            <div
              ref={previewRef}
              className="flex-1 overflow-auto p-4 markdown-content text-gray-800 dark:text-gray-200 leading-relaxed"
              style={{ fontSize: `${fontSize}px`, lineHeight: 1.8 }}
            >
              {value ? (
                <ReactMarkdown>{content}</ReactMarkdown>
              ) : (
                <span className="text-gray-400">暂无内容</span>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default MarkdownEditor
