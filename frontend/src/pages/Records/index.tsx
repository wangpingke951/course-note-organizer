
import React, { useState, useEffect } from 'react'
import {
  Card,
  Button,
  Space,
  Tag,
  Input,
  Modal,
  Form,
  App,
  Dropdown,
} from 'antd'
import {
  PlusOutlined,
  SearchOutlined,
  EditOutlined,
  DeleteOutlined,
  EyeOutlined,
  FileTextOutlined,
  LinkOutlined,
  PictureOutlined,
  AudioOutlined,
} from '@ant-design/icons'

import dayjs from 'dayjs'
import { useAppStore } from '@/stores/appStore'
import MultiModalInput from '@/components/MultiModalInput'
import MarkdownEditor from '@/components/MarkdownEditor'
import apiService from '@/services/api'

interface Record {
  id: number
  title: string
  content: string
  summary: string
  sourceType: 'text' | 'url' | 'image' | 'file' | 'audio'
  tags: string[]
  createdAt: string
  updatedAt: string
}

const Records: React.FC = () => {
  const [records, setRecords] = useState<Record[]>([])
  const [_loading, setLoading] = useState(false)
  const [searchText, setSearchText] = useState('')
  const [modalVisible, setModalVisible] = useState(false)
  const [multiModalVisible, setMultiModalVisible] = useState(false)
  const [editingRecord, setEditingRecord] = useState<Record | null>(null)
  const [form] = Form.useForm()
  
  const { message } = App.useApp()
  const { addNotification } = useAppStore()

  // 加载记录数据
  useEffect(() => {
    loadRecords()
  }, [])

  // 加载记录列表
  const loadRecords = async () => {
    setLoading(true)
    try {
      const response = await apiService.getRecords({
        page: 1,
        pageSize: 10
      })
      setRecords(response.records || [])
    } catch (error) {
      console.error('加载记录失败:', error)
      message.error('加载记录失败，请检查后端服务是否启动')
      setRecords([])
    } finally {
      setLoading(false)
    }
  }

  const getSourceTypeIcon = (type: string) => {
    switch (type) {
      case 'text':
        return <FileTextOutlined className="text-blue-500" />
      case 'url':
        return <LinkOutlined className="text-green-500" />
      case 'image':
        return <PictureOutlined className="text-purple-500" />
      case 'audio':
        return <AudioOutlined className="text-orange-500" />
      default:
        return <FileTextOutlined />
    }
  }

  const getSourceTypeText = (type: string) => {
    const typeMap: { [key: string]: string } = {
      text: '文本',
      url: '链接',
      image: '图片',
      file: '文件',
      audio: '音频'
    }
    return typeMap[type] || type
  }

  const filteredRecords = records.filter(record => {
    const matchesSearch = record.title.toLowerCase().includes(searchText.toLowerCase()) ||
                         record.content.toLowerCase().includes(searchText.toLowerCase()) ||
                         record.summary.toLowerCase().includes(searchText.toLowerCase())
    return matchesSearch
  })

  const handleEdit = (record: Record) => {
    setEditingRecord(record)
    setModalVisible(true)
    form.setFieldsValue({
      ...record,
      tags: record.tags.join(',')
    })
  }

  const handleView = (record: Record) => {
    Modal.info({
      title: record.title,
      width: 600,
      content: (
        <div className="space-y-4">
          <div>
            <strong>摘要：</strong>
            <p>{record.summary}</p>
          </div>
          <div>
            <strong>内容：</strong>
            <div className="mt-2 border rounded">
              <MarkdownEditor
                value={record.content}
                readonly
                minHeight={150}
              />
            </div>
          </div>
          <div>
            <strong>标签：</strong>
            <Space size={[0, 8]} wrap>
              {record.tags.map(tag => (
                <Tag key={tag}>{tag}</Tag>
              ))}
            </Space>
          </div>
          <div>
            <strong>创建时间：</strong>
            <span>{dayjs(record.createdAt).format('YYYY-MM-DD HH:mm:ss')}</span>
          </div>
        </div>
      )
    })
  }

  const handleDelete = async (id: number) => {
    try {
      await apiService.delete(`/records/${id}`)
      setRecords(records.filter(record => record.id !== id))
      message.success('记录删除成功')
      addNotification({
        id: Math.random().toString(36).substr(2, 9),
        timestamp: Date.now(),
        type: 'success',
        title: '记录删除',
        message: '成功删除记录'
      })
    } catch (error) {
      console.error('删除记录失败:', error)
      message.error('删除记录失败')
    }
  }

  const handleSubmit = async (values: any) => {
    try {
      if (editingRecord) {
        // 编辑记录 - 调用后端API
        const updated = await apiService.updateRecord(editingRecord.id, {
          content: values.content,
          summary: values.summary || values.title,
          tags: values.tags ? values.tags.split(',').map((t: string) => t.trim()) : undefined
        })
        setRecords(records.map(record =>
          record.id === editingRecord.id ? { ...record, ...updated } : record
        ))
        message.success('记录更新成功')
        addNotification({
          id: Math.random().toString(36).substr(2, 9),
          timestamp: Date.now(),
          type: 'success',
          title: '记录更新',
          message: '记录已成功更新'
        })
      } else {
        // 添加新记录 - 调用后端API
        const result = await apiService.createRecord({
          source_type: 'text',
          content: values.content,
          summary: values.summary || values.title,
          tags: values.tags ? values.tags.split(',').map((t: string) => t.trim()) : []
        })
        setRecords([result, ...records])
        message.success('记录添加成功')
        addNotification({
          id: Math.random().toString(36).substr(2, 9),
          timestamp: Date.now(),
          type: 'success',
          title: '记录添加',
          message: '新记录已成功添加'
        })
      }
      setModalVisible(false)
      form.resetFields()
    } catch (error) {
      message.error('操作失败')
    }
  }

  return (
    <div className="space-y-6">
      {/* 页面标题和操作栏 */}
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-[#1d1d1f] dark:text-white tracking-tight">碎片记录</h1>
        <Button
          type="primary"
          icon={<PlusOutlined />}
          onClick={() => setMultiModalVisible(true)}
          className="rounded-full"
        >
          新建记录
        </Button>
      </div>
      
      {/* 搜索栏 */}
      <div className="w-full max-w-2xl">
        <Input
          placeholder="搜索碎片记录与笔记..."
          prefix={<SearchOutlined className="text-[#86868b]" />}
          value={searchText}
          onChange={e => setSearchText(e.target.value)}
          className="w-full h-10 rounded-full apple-search-input"
        />
      </div>
      
      {/* 记录卡片列表 */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {filteredRecords.length === 0 ? (
          <div className="col-span-full text-center py-20 text-gray-400 dark:text-gray-500">
            <FileTextOutlined className="text-5xl mb-4" />
            <p className="text-lg">暂无碎片记录</p>
            <p className="text-sm mt-1">点击上方「新建记录」开始添加</p>
          </div>
        ) : (
          filteredRecords.map(record => (
              <Dropdown
                key={record.id}
                trigger={['contextMenu']}
                menu={{
                  items: [
                    { key: 'view', icon: <EyeOutlined />, label: '查看详情' },
                    { key: 'edit', icon: <EditOutlined />, label: '编辑' },
                    { type: 'divider' },
                    { key: 'delete', icon: <DeleteOutlined />, label: '删除', danger: true },
                  ],
                  onClick: ({ key }) => {
                    switch (key) {
                      case 'view':
                        handleView(record)
                        break
                      case 'edit':
                        handleEdit(record)
                        break
                      case 'delete':
                        Modal.confirm({
                          title: '确认删除',
                          content: '确定要删除这条记录吗？删除后无法恢复。',
                          okText: '确定',
                          cancelText: '取消',
                          okType: 'danger',
                          onOk: () => handleDelete(record.id),
                        })
                        break
                    }
                  },
                }}
              >
                <Card
                  className="apple-card cursor-context-menu"
                  size="small"
                  styles={{ body: { padding: 20 } }}
                >
                  {/* 来源类型 + 日期 */}
                  <div className="flex items-center justify-between mb-3">
                    <Space size={6}>
                      <span className="text-base">{getSourceTypeIcon(record.sourceType)}</span>
                      <span className="text-xs text-[#86868b] font-medium">{getSourceTypeText(record.sourceType)}</span>
                    </Space>
                    <span className="text-xs text-[#86868b]">
                      {dayjs(record.createdAt).format('MM-DD HH:mm')}
                    </span>
                  </div>

                  {/* 标题 */}
                  <h3 className="text-base font-semibold mb-2 leading-snug line-clamp-1 text-[#1d1d1f] dark:text-white">
                    {record.title}
                  </h3>

                  {/* 摘要 */}
                  <p className="text-sm text-[#86868b] dark:text-gray-400 line-clamp-2 leading-relaxed mb-3">
                    {record.summary}
                  </p>

                  {/* 标签 */}
                  {record.tags.length > 0 && (
                    <Space size={[4, 4]} wrap className="mb-3">
                      {record.tags.map(tag => (
                        <Tag key={tag} color="blue" className="text-xs m-0 rounded-full px-2.5">
                          {tag}
                        </Tag>
                      ))}
                    </Space>
                  )}

                  {/* 操作区 */}
                  <div className="flex justify-end gap-1 pt-3 border-t border-gray-50 dark:border-gray-700/50">
                    <Button type="text" size="small" icon={<EyeOutlined />} onClick={() => handleView(record)}>
                      查看
                    </Button>
                    <Button type="text" size="small" icon={<EditOutlined />} onClick={() => handleEdit(record)}>
                      编辑
                    </Button>
                  </div>
                </Card>
              </Dropdown>
            ))
        )}
      </div>
      
      {/* 记录总数 */}
      <div className="text-center text-sm text-gray-500 dark:text-gray-400 mt-8">
        共 {filteredRecords.length} 条记录
      </div>
      
      {/* 编辑/添加记录模态框 */}
      <Modal
        title={editingRecord ? '编辑记录' : '新建记录'}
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
            <Input placeholder="请输入记录标题" />
          </Form.Item>

          <Form.Item
            name="content"
            label="内容"
            rules={[{ required: true, message: '请输入内容' }]}
          >
            <MarkdownEditor
              minHeight={300}
              placeholder="请输入记录内容（支持Markdown格式）"
            />
          </Form.Item>

          <Form.Item
            name="summary"
            label="摘要"
          >
            <Input placeholder="请输入摘要（可选）" />
          </Form.Item>

          <Form.Item
            name="tags"
            label="标签"
          >
            <Input placeholder="多个标签请用逗号分隔" />
          </Form.Item>

          <Form.Item className="text-right mb-0">
            <Space>
              <Button onClick={() => { setModalVisible(false); form.resetFields() }}>
                取消
              </Button>
              <Button type="primary" htmlType="submit">
                {editingRecord ? '更新' : '添加'}
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>

      {/* 多模态输入模态框 */}
      <MultiModalInput
        visible={multiModalVisible}
        onClose={() => setMultiModalVisible(false)}
        onRecordCreated={(_result) => {
          // 重新加载记录列表，确保数据同步
          loadRecords()
          setMultiModalVisible(false)
          // 这里不再需要重复显示成功消息，因为MultiModalInput已经显示了
        }}
      />
    </div>
  )
}

export default Records