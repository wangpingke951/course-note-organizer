import React, { useState, useEffect } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { Card, Input, Select, Button, Space, Tag, App } from 'antd'
import { SaveOutlined, ArrowLeftOutlined, BulbOutlined } from '@ant-design/icons'
import MarkdownEditor from '@/components/MarkdownEditor'
import apiService from '@/services/api'

const categoryOptions = [
  { value: 'study_notes', label: '学习笔记' },
  { value: 'algorithm_summary', label: '算法总结' },
  { value: 'concept_notes', label: '概念笔记' },
  { value: 'meeting_minutes', label: '会议纪要' },
  { value: 'weekly_report', label: '周报' },
  { value: 'research_paper', label: '研究论文' },
  { value: 'default', label: '通用整理' },
]

interface EditorState {
  title: string
  content: string
  summary: string
  tags: string[]
}

const NoteEditor: React.FC = () => {
  const navigate = useNavigate()
  const location = useLocation()
  const { message } = App.useApp()

  const state = location.state as EditorState | null

  const [title, setTitle] = useState(state?.title || '')
  const [content, setContent] = useState(state?.content || '')
  const [category, setCategory] = useState('default')
  const [tags, setTags] = useState<string[]>(state?.tags || [])
  const [tagInput, setTagInput] = useState('')
  const [saving, setSaving] = useState(false)
  const [classifying, setClassifying] = useState(false)

  useEffect(() => {
    if (!state) {
      navigate('/records', { replace: true })
    }
  }, [state, navigate])

  const handleClassify = async () => {
    if (!content.trim()) return
    setClassifying(true)
    try {
      const result = await apiService.classifyText(content)
      if (result?.category) {
        setCategory(result.category)
        const info = categoryOptions.find((c) => c.value === result.category)
        message.success(`智能分类建议: ${info?.label || result.category} (置信度: ${(result.confidence * 100).toFixed(1)}%)`)
      }
    } catch {
      message.error('分类服务暂时不可用')
    } finally {
      setClassifying(false)
    }
  }

  const handleAddTag = () => {
    const trimmed = tagInput.trim()
    if (trimmed && !tags.includes(trimmed)) {
      setTags([...tags, trimmed])
    }
    setTagInput('')
  }

  const handleRemoveTag = (tag: string) => {
    setTags(tags.filter((t) => t !== tag))
  }

  const handleSave = async () => {
    if (!title.trim()) {
      message.warning('请输入标题')
      return
    }
    if (!content.trim()) {
      message.warning('请输入内容')
      return
    }

    setSaving(true)
    try {
      await apiService.createNote({
        title: title.trim(),
        content: content.trim(),
        category,
        tags,
      })
      message.success('笔记保存成功')
      navigate('/notes')
    } catch {
      message.error('笔记保存失败')
    } finally {
      setSaving(false)
    }
  }

  if (!state) return null

  return (
    <div className="p-6 max-w-7xl 2xl:max-w-[90%] mx-auto space-y-4">
      <div className="flex items-center justify-between">
        <Button
          icon={<ArrowLeftOutlined />}
          type="text"
          onClick={() => navigate(-1)}
        >
          返回
        </Button>
        <Button
          type="primary"
          icon={<SaveOutlined />}
          onClick={handleSave}
          loading={saving}
        >
          保存笔记
        </Button>
      </div>

      <Card>
        <Space direction="vertical" size="middle" className="w-full">
          <div>
            <label className="text-sm font-medium text-gray-500 mb-1 block">标题</label>
            <Input
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="输入笔记标题"
              size="large"
            />
          </div>

          <div className="flex gap-4">
            <div className="flex-1">
              <label className="text-sm font-medium text-gray-500 mb-1 block">
                分类
                <Button
                  type="link"
                  size="small"
                  icon={<BulbOutlined />}
                  onClick={handleClassify}
                  loading={classifying}
                  className="ml-2"
                >
                  智能分类
                </Button>
              </label>
              <Select
                value={category}
                onChange={setCategory}
                options={categoryOptions}
                className="w-full"
              />
            </div>
            <div className="flex-[2]">
              <label className="text-sm font-medium text-gray-500 mb-1 block">标签（回车添加）</label>
              <div className="flex flex-wrap gap-2 mb-2">
                {tags.map((tag) => (
                  <Tag
                    key={tag}
                    closable
                    onClose={() => handleRemoveTag(tag)}
                    color="blue"
                  >
                    {tag}
                  </Tag>
                ))}
              </div>
              <Input
                value={tagInput}
                onChange={(e) => setTagInput(e.target.value)}
                onPressEnter={handleAddTag}
                placeholder={tags.length > 0 ? '继续添加标签...' : '输入标签后按回车'}
              />
            </div>
          </div>
        </Space>
      </Card>

      <Card styles={{ body: { padding: 0 } }}>
        <MarkdownEditor
          value={content}
          onChange={setContent}
          minHeight={500}
          placeholder="在这里编辑 Markdown 内容..."
        />
      </Card>

      <div className="flex justify-end">
        <Button
          type="primary"
          size="large"
          icon={<SaveOutlined />}
          onClick={handleSave}
          loading={saving}
        >
          保存笔记
        </Button>
      </div>
    </div>
  )
}

export default NoteEditor
