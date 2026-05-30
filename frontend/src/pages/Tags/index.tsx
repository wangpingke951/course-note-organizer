import React, { useState, useEffect } from 'react'
import { Card, Tag, Button, Input, App, Tooltip, Empty } from 'antd'
import { PlusOutlined } from '@ant-design/icons'
import apiService from '@/services/api'

interface TagItem {
  id: number
  name: string
  color?: string
  description?: string
}

const TAG_COLORS = [
  'magenta', 'red', 'volcano', 'orange', 'gold',
  'lime', 'green', 'cyan', 'blue', 'geekblue',
  'purple',
]

const Tags: React.FC = () => {
  const [tags, setTags] = useState<TagItem[]>([])
  const [loading, setLoading] = useState(false)
  const [inputVisible, setInputVisible] = useState(false)
  const [inputValue, setInputValue] = useState('')
  const { message } = App.useApp()

  useEffect(() => {
    loadTags()
  }, [])

  const loadTags = async () => {
    setLoading(true)
    try {
      const data = await apiService.getTags({ popular: true })
      setTags(data || [])
    } catch {
      setTags([])
    } finally {
      setLoading(false)
    }
  }

  const handleClose = async (tag: TagItem) => {
    try {
      await apiService.deleteTag(tag.id)
      setTags(tags.filter(t => t.id !== tag.id))
      message.success('标签删除成功')
    } catch {
      message.error('标签删除失败')
    }
  }

  const showInput = () => {
    setInputVisible(true)
  }

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setInputValue(e.target.value)
  }

  const handleInputConfirm = async () => {
    const name = inputValue.trim()
    if (name) {
      try {
        const newTag = await apiService.createTag({ name })
        setTags([...tags, newTag])
        message.success('标签添加成功')
      } catch {
        message.error('标签添加失败')
      }
    }
    setInputVisible(false)
    setInputValue('')
  }

  const getTagColor = (_name: string, index: number) => {
    return TAG_COLORS[index % TAG_COLORS.length]
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-[#1d1d1f] dark:text-white tracking-tight">
            标签管理
          </h1>
          <p className="text-sm text-[#86868b] mt-1">
            共 {tags.length} 个标签
          </p>
        </div>
        <Button
          type="primary"
          icon={<PlusOutlined />}
          onClick={showInput}
          className="rounded-full"
        >
          新建标签
        </Button>
      </div>

      <Card loading={loading} className="apple-card min-h-[300px]">
        {tags.length === 0 && !inputVisible ? (
          <Empty
            description="暂无标签"
            className="py-16"
          >
            <Button type="primary" icon={<PlusOutlined />} onClick={showInput} className="rounded-full">
              创建第一个标签
            </Button>
          </Empty>
        ) : (
          <div className="flex flex-wrap gap-3">
            {tags.map((tag, index) => (
              <div
                key={tag.id}
                className="group flex items-center gap-1 px-1.5 py-0.5 rounded-full hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors"
              >
                <Tag
                  closable
                  onClose={() => handleClose(tag)}
                  color={tag.color || getTagColor(tag.name, index)}
                  className="text-sm px-3 py-1 !mr-0 rounded-full"
                >
                  {tag.name}
                </Tag>
                {tag.description && (
                  <Tooltip title={tag.description}>
                    <span className="text-xs text-gray-400 hidden group-hover:inline cursor-help">ⓘ</span>
                  </Tooltip>
                )}
              </div>
            ))}

            {inputVisible && (
              <Input
                type="text"
                size="small"
                style={{ width: 120 }}
                value={inputValue}
                onChange={handleInputChange}
                onBlur={handleInputConfirm}
                onPressEnter={handleInputConfirm}
                autoFocus
              />
            )}
          </div>
        )}
      </Card>
    </div>
  )
}

export default Tags
