import React, { useState, useEffect, useCallback } from 'react'
import { Card, Table, Button, Space, Tag, Input, Select, Modal, Form, App, Popconfirm, Tooltip } from 'antd'
import { PlusOutlined, SearchOutlined, EditOutlined, DeleteOutlined, EyeOutlined, BookOutlined, DownloadOutlined, BulbOutlined } from '@ant-design/icons'
import dayjs from 'dayjs'
import { useAppStore } from '@/stores/appStore'
import apiService from '@/services/api'
import MarkdownEditor from '@/components/MarkdownEditor'
import type { ColumnsType } from 'antd/es/table'

const { Option } = Select

interface Note {
  id: number
  title: string
  content: string
  content_preview?: string
  category: string
  tags: string[]
  linked_records_count?: number
  created_at: string
  updated_at: string
}

const Notes: React.FC = () => {
  const [notes, setNotes] = useState<Note[]>([])
  const [loading, setLoading] = useState(false)
  const [searchText, setSearchText] = useState('')
  const [categoryFilter, setCategoryFilter] = useState<string>('')
  const [modalVisible, setModalVisible] = useState(false)
  const [viewModalVisible, setViewModalVisible] = useState(false)
  const [editingNote, setEditingNote] = useState<Note | null>(null)
  const [viewingNote, setViewingNote] = useState<Note | null>(null)
  const [form] = Form.useForm()
  const [classifying, setClassifying] = useState(false)

  const { message } = App.useApp()
  const { addNotification } = useAppStore()

  const loadNotes = useCallback(async () => {
    setLoading(true)
    try {
      const result = await apiService.getNotes({ pageSize: 100 })
      setNotes(Array.isArray(result?.notes) ? result.notes : [])
    } catch (error: any) {
      message.error('获取笔记列表失败')
    } finally {
      setLoading(false)
    }
  }, [message])

  useEffect(() => {
    loadNotes()
  }, [loadNotes])

  const getCategoryInfo = (category: string) => {
    const categoryMap: { [key: string]: { label: string; color: string } } = {
      study_notes: { label: '学习笔记', color: 'blue' },
      algorithm_summary: { label: '算法总结', color: 'purple' },
      concept_notes: { label: '概念笔记', color: 'cyan' },
      meeting_minutes: { label: '会议纪要', color: 'orange' },
      weekly_report: { label: '周报', color: 'green' },
      research_paper: { label: '研究论文', color: 'red' },
      default: { label: '通用整理', color: 'geekblue' }
    }
    return categoryMap[category] || { label: category || '未分类', color: 'default' }
  }

  const columns: ColumnsType<Note> = [
    {
      title: '标题',
      dataIndex: 'title',
      key: 'title',
      width: 200,
      render: (text) => (
        <div className="flex items-center space-x-2">
          <BookOutlined className="text-blue-500" />
          <span className="font-medium">{text}</span>
        </div>
      ),
    },
    {
      title: '分类',
      dataIndex: 'category',
      key: 'category',
      width: 100,
      render: (category: string) => {
        const info = getCategoryInfo(category)
        return <Tag color={info.color}>{info.label}</Tag>
      },
    },
    {
      title: '标签',
      dataIndex: 'tags',
      key: 'tags',
      width: 200,
      render: (tags: string[]) => (
        <Space size={[0, 8]} wrap>
          {(tags || []).map(tag => (
            <Tag key={tag} color="blue">
              {tag}
            </Tag>
          ))}
        </Space>
      ),
    },
    {
      title: '关联记录',
      dataIndex: 'linked_records_count',
      key: 'linked_records_count',
      width: 80,
      render: (count: number) => count || 0,
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 150,
      render: (date: string) => date ? dayjs(date).format('YYYY-MM-DD HH:mm') : '-',
    },
    {
      title: '操作',
      key: 'action',
      width: 200,
      render: (_, note) => (
        <Space size="small">
          <Tooltip title="查看详情">
            <Button
              type="text"
              icon={<EyeOutlined />}
              size="small"
              onClick={() => handleView(note)}
            />
          </Tooltip>
          <Tooltip title="编辑">
            <Button
              type="text"
              icon={<EditOutlined />}
              size="small"
              onClick={() => handleEdit(note)}
            />
          </Tooltip>
          <Tooltip title="导出">
            <Button
              type="text"
              icon={<DownloadOutlined />}
              size="small"
              onClick={() => handleExport(note)}
            />
          </Tooltip>
          <Tooltip title="删除">
            <Popconfirm
              title="确定删除这条笔记吗？"
              onConfirm={() => handleDelete(note.id)}
              okText="确定"
              cancelText="取消"
            >
              <Button
                type="text"
                icon={<DeleteOutlined />}
                size="small"
                danger
              />
            </Popconfirm>
          </Tooltip>
        </Space>
      ),
    },
  ]

  const filteredNotes = notes.filter(note => {
    const matchesSearch = note.title.toLowerCase().includes(searchText.toLowerCase())
    const matchesCategory = !categoryFilter || note.category === categoryFilter
    return matchesSearch && matchesCategory
  })

  const handleAdd = () => {
    setEditingNote(null)
    setModalVisible(true)
    form.resetFields()
  }

  const handleEdit = (note: Note) => {
    setEditingNote(note)
    setModalVisible(true)
    form.setFieldsValue({
      title: note.title,
      content: note.content,
      category: note.category,
      tags: (note.tags || []).join(',')
    })
  }

  const handleView = async (note: Note) => {
    try {
      const detail = await apiService.getNoteById(note.id)
      setViewingNote(detail)
    } catch {
      setViewingNote(note)
    }
    setViewModalVisible(true)
  }

  const handleDelete = async (id: number) => {
    try {
      await apiService.deleteNote(id)
      setNotes(notes.filter(note => note.id !== id))
      message.success('笔记删除成功')
      addNotification({
        id: Math.random().toString(36).substr(2, 9),
        timestamp: Date.now(),
        type: 'success',
        title: '笔记删除',
        message: '笔记已成功删除'
      })
    } catch (error) {
      message.error('笔记删除失败')
    }
  }

  const handleExport = async (note: Note, format: string = 'markdown') => {
    try {
      const result = await apiService.exportNote({
        note_id: note.id,
        format,
        include_sources: true,
      })
      const blob = new Blob([result.content], { type: result.mime_type })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = result.filename
      a.click()
      URL.revokeObjectURL(url)
      message.success('导出成功')
    } catch {
      message.error('导出失败')
    }
  }

  const handleClassify = async () => {
    const content = form.getFieldValue('content')
    if (!content || !content.trim()) {
      message.warning('请先输入笔记内容')
      return
    }
    setClassifying(true)
    try {
      const result = await apiService.classifyText(content)
      form.setFieldsValue({ category: result.category })
      const info = getCategoryInfo(result.category)
      message.success(`智能分类建议: ${info.label} (置信度: ${(result.confidence * 100).toFixed(1)}%)`)
    } catch {
      message.error('分类服务暂时不可用')
    } finally {
      setClassifying(false)
    }
  }

  const handleSubmit = async (values: any) => {
    try {
      const noteData = {
        title: values.title,
        content: values.content,
        tags: values.tags ? values.tags.split(',').map((t: string) => t.trim()) : [],
        category: values.category
      }

      if (editingNote) {
        await apiService.updateNote(editingNote.id, noteData)
        message.success('笔记更新成功')
      } else {
        await apiService.createNote(noteData)
        message.success('笔记创建成功')
      }

      setModalVisible(false)
      form.resetFields()
      loadNotes()
    } catch (error) {
      message.error('操作失败')
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-[#1d1d1f] dark:text-white tracking-tight">我的笔记</h1>
        <Button
          type="primary"
          icon={<PlusOutlined />}
          onClick={handleAdd}
          className="rounded-full"
        >
          添加笔记
        </Button>
      </div>

      <div className="flex flex-wrap gap-4 items-center">
        <Input
          placeholder="搜索笔记标题..."
          prefix={<SearchOutlined className="text-[#86868b]" />}
          value={searchText}
          onChange={e => setSearchText(e.target.value)}
          className="w-64 h-10 rounded-full apple-search-input"
        />

        <Select
          placeholder="分类筛选"
          value={categoryFilter}
          onChange={setCategoryFilter}
          className="w-32"
          allowClear
        >
          <Option value="study_notes">学习笔记</Option>
          <Option value="algorithm_summary">算法总结</Option>
          <Option value="concept_notes">概念笔记</Option>
          <Option value="meeting_minutes">会议纪要</Option>
          <Option value="research_paper">研究论文</Option>
        </Select>
      </div>

      <Card className="apple-card" styles={{ body: { padding: 0 } }}>
        <Table
          columns={columns}
          dataSource={filteredNotes}
          rowKey="id"
          loading={loading}
          pagination={{
            pageSize: 10,
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total, range) =>
              `第 ${range[0]}-${range[1]} 条，共 ${total} 条笔记`,
          }}
          scroll={{ x: 800 }}
          className="apple-table"
        />
      </Card>

      <Modal
        title={editingNote ? '编辑笔记' : '添加笔记'}
        open={modalVisible}
        onCancel={() => {
          setModalVisible(false)
          form.resetFields()
        }}
        footer={null}
        width={600}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
        >
          <Form.Item
            name="title"
            label="标题"
            rules={[{ required: true, message: '请输入标题' }]}
          >
            <Input placeholder="请输入笔记标题" />
          </Form.Item>

          <div className="flex gap-2 items-start">
            <Form.Item
              name="category"
              label="分类"
              rules={[{ required: true, message: '请选择分类' }]}
              className="flex-1"
            >
              <Select placeholder="请选择分类">
                <Option value="study_notes">学习笔记</Option>
                <Option value="algorithm_summary">算法总结</Option>
                <Option value="concept_notes">概念笔记</Option>
                <Option value="meeting_minutes">会议纪要</Option>
                <Option value="weekly_report">周报</Option>
                <Option value="research_paper">研究论文</Option>
                <Option value="default">通用整理</Option>
              </Select>
            </Form.Item>
            <Button
              icon={<BulbOutlined />}
              loading={classifying}
              onClick={handleClassify}
              className="whitespace-nowrap mt-[30px]"
            >
              智能分类
            </Button>
          </div>

          <Form.Item
            name="content"
            label="内容"
            rules={[{ required: true, message: '请输入内容' }]}
          >
            <MarkdownEditor
              minHeight={300}
              placeholder="请输入笔记内容（支持Markdown格式）"
            />
          </Form.Item>

          <Form.Item
            name="tags"
            label="标签"
          >
            <Input placeholder="请输入标签，用逗号分隔" />
          </Form.Item>

          <Form.Item className="text-right mb-0">
            <Space>
              <Button onClick={() => setModalVisible(false)}>
                取消
              </Button>
              <Button type="primary" htmlType="submit">
                {editingNote ? '更新' : '添加'}
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>

      <Modal
        title={viewingNote?.title || '笔记详情'}
        open={viewModalVisible}
        onCancel={() => setViewModalVisible(false)}
        footer={[
          <Button key="export" type="primary" icon={<DownloadOutlined />}
            onClick={() => viewingNote && handleExport(viewingNote)}>
            导出
          </Button>,
          <Button key="close" onClick={() => setViewModalVisible(false)}>
            关闭
          </Button>,
        ]}
        width={800}
        className="apple-modal"
      >
        {viewingNote && (
          <div className="space-y-5">
            <div className="flex items-center gap-4 flex-wrap">
              <span className="text-sm text-[#86868b]">
                分类：<Tag color={getCategoryInfo(viewingNote.category).color} className="ml-1">{getCategoryInfo(viewingNote.category).label}</Tag>
              </span>
              <span className="text-sm text-[#86868b]">
                创建时间：{dayjs(viewingNote.created_at).format('YYYY-MM-DD HH:mm')}
              </span>
            </div>

            {(viewingNote.tags || []).length > 0 && (
              <div>
                <span className="text-sm text-[#86868b] mr-2">标签：</span>
                <Space size={[4, 4]} wrap>
                  {(viewingNote.tags || []).map(tag => (
                    <Tag key={tag} className="rounded-full px-2.5">{tag}</Tag>
                  ))}
                </Space>
              </div>
            )}

            <div>
              <span className="text-sm font-medium text-[#1d1d1f] dark:text-white block mb-2">内容：</span>
              <div className="apple-card overflow-hidden">
                <MarkdownEditor
                  value={viewingNote.content}
                  readonly
                  minHeight={200}
                />
              </div>
            </div>
          </div>
        )}
      </Modal>
    </div>
  )
}

export default Notes
