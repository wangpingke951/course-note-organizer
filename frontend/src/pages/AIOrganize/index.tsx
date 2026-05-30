import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { Card, Button, Space, Tag, Input, Select, Form, message, Row, Col, Alert, Progress, Typography, List } from 'antd'
import { RobotOutlined, SyncOutlined, CheckCircleOutlined, StopOutlined, PlayCircleOutlined } from '@ant-design/icons'
import { useAppStore } from '@/stores/appStore'
import { apiService } from '@/services/api'
import type { NoteRecord } from '@/types'

const { Title } = Typography
const { Option } = Select
const { TextArea } = Input

interface Record extends NoteRecord {
  selected: boolean
}

const AIOrganize: React.FC = () => {
  const [records, setRecords] = useState<Record[]>([])
  const [loading, setLoading] = useState(false)
  const [selectedRecords, setSelectedRecords] = useState<number[]>([])
  const [isOrganizing, setIsOrganizing] = useState(false)
  const [organizeProgress, setOrganizeProgress] = useState(0)
  const [organizeStatus, setOrganizeStatus] = useState<string>('')
  const [selectedModel, setSelectedModel] = useState('deepseek-v4-flash')
  const [selectedTemplate, setSelectedTemplate] = useState('study_notes')
  const [customInstructions, setCustomInstructions] = useState('')
  const [form] = Form.useForm()

  const navigate = useNavigate()
  const { addNotification } = useAppStore()

  useEffect(() => {
    setLoading(true)
    apiService.getRecords({ pageSize: 100 })
      .then(res => {
        const recordsWithSelection = (res.records || []).map((record: NoteRecord) => ({
          ...record,
          selected: false
        }))
        setRecords(recordsWithSelection)
      })
      .catch(() => {
        message.error('获取记录列表失败')
      })
      .finally(() => {
        setLoading(false)
      })
  }, [])

  const modelOptions = [
    { value: 'deepseek-v4-flash', label: 'DeepSeek V4 Flash', description: '轻量版，快速响应，适合日常笔记整理' },
    { value: 'deepseek-v4-pro', label: 'DeepSeek V4 Pro', description: '高级版，更强推理能力，适合复杂文档组织' },
    { value: 'zhipu', label: '智谱AI', description: '国产大模型，专业领域表现优秀' },
    { value: 'wenxin', label: '百度文心一言', description: '知识问答和文本生成' }
  ]

  const templateOptions = [
    { value: 'study_notes', label: '学习笔记', description: '结构化学习笔记，含核心概念、知识体系、重点难点' },
    { value: 'algorithm_summary', label: '算法总结', description: '算法原理、复杂度分析、代码实现、对比' },
    { value: 'concept_notes', label: '概念笔记', description: '概念提取、辨析、知识框架构建' },
    { value: 'meeting_minutes', label: '会议纪要', description: '会议讨论要点、决议、行动计划' },
    { value: 'weekly_report', label: '周报', description: '工作总结、问题、下周计划' },
    { value: 'research_paper', label: '研究论文', description: '研究背景、方法、发现、结论' },
    { value: 'default', label: '通用整理', description: '自动分析内容类型并选择合适的结构' }
  ]

  const handleRecordSelect = (recordId: number, selected: boolean) => {
    setRecords(records.map(record =>
      record.id === recordId ? { ...record, selected } : record
    ))

    if (selected) {
      setSelectedRecords([...selectedRecords, recordId])
    } else {
      setSelectedRecords(selectedRecords.filter(id => id !== recordId))
    }
  }

  const handleSelectAll = (selected: boolean) => {
    setRecords(records.map(record => ({ ...record, selected })))
    setSelectedRecords(selected ? records.map(record => record.id) : [])
  }

  const handleOrganize = async () => {
    if (selectedRecords.length === 0) {
      message.warning('请至少选择一条记录进行组织')
      return
    }

    setIsOrganizing(true)
    setOrganizeProgress(0)
    setOrganizeStatus('analyzing')

    // 模拟进度条动画
    const progressTimer = setInterval(() => {
      setOrganizeProgress(prev => {
        if (prev >= 90) {
          clearInterval(progressTimer)
          return 90
        }
        return prev + Math.random() * 15
      })
    }, 800)

    // 更新状态文字
    const statusSequence = [
      { delay: 0, label: '正在分析记录内容...' },
      { delay: 2000, label: '正在提取关键信息并归类...' },
      { delay: 4000, label: '正在生成结构化文档...' },
    ]

    const statusTimers = statusSequence.map(({ delay, label }) =>
      setTimeout(() => {
        setOrganizeStatus(label)
      }, delay)
    )

    try {
      const result = await apiService.organizeRecords({
        record_ids: selectedRecords,
        template_name: selectedTemplate === 'custom' ? 'default' : selectedTemplate,
        instructions: customInstructions || undefined,
        model_name: selectedModel,
        auto_save: true
      })

      clearInterval(progressTimer)
      statusTimers.forEach(t => clearTimeout(t))

      setOrganizeProgress(100)
      setOrganizeStatus('completed')

      addNotification({
        id: Math.random().toString(36).substr(2, 9),
        timestamp: Date.now(),
        type: 'success',
        title: 'AI组织完成',
        message: `成功整理了 ${selectedRecords.length} 条记录${result.note ? '，已自动保存到笔记' : ''}`
      })

      // 跳转到 Markdown 编辑页面
      navigate('/note-editor', {
        state: {
          title: '',
          content: result.content || '',
          summary: '',
          tags: [],
        },
      })

    } catch (error: any) {
      clearInterval(progressTimer)
      statusTimers.forEach(t => clearTimeout(t))

      setOrganizeProgress(0)
      setOrganizeStatus('error')

      const errorMsg = error?.response?.data?.message || error?.message || '组织过程失败'
      message.error(errorMsg)
    } finally {
      setIsOrganizing(false)
    }
  }

  const handleStopOrganization = () => {
    setIsOrganizing(false)
    setOrganizeProgress(0)
    setOrganizeStatus('')
    message.info('组织过程已停止')
  }

  const renderStatusIcon = () => {
    if (isOrganizing) {
      return <SyncOutlined spin className="text-blue-500" />
    }
    if (organizeStatus === 'completed') {
      return <CheckCircleOutlined className="text-green-500" />
    }
    if (organizeStatus === 'error') {
      return <StopOutlined className="text-red-500" />
    }
    return <RobotOutlined />
  }

  const renderStatusText = () => {
    if (isOrganizing) {
      return typeof organizeStatus === 'string' && organizeStatus.includes('正在')
        ? organizeStatus
        : '组织中...'
    }
    if (organizeStatus === 'completed') return '完成'
    if (organizeStatus === 'error') return '失败'
    return '等待开始'
  }

  return (
    <div className="space-y-6">
      <Title level={2}>
        <RobotOutlined className="mr-2" />
        AI智能组织
      </Title>

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={12}>
          <Card title="选择记录" className="h-full" styles={{ body: { overflow: 'auto', maxHeight: '560px' } }}>
            <div className="space-y-4">
              <div className="flex justify-between items-center">
                <span>选择要整理的记录 ({selectedRecords.length} 条已选)</span>
                <Button
                  type="link"
                  onClick={() => handleSelectAll(true)}
                >
                  全选
                </Button>
              </div>

              <List
                dataSource={records}
                loading={loading}
                locale={{ emptyText: '暂无记录，请先在记录管理中添加' }}
                renderItem={(record) => (
                  <List.Item
                    className={`p-3 border rounded cursor-pointer transition-colors ${
                      record.selected
                        ? 'border-blue-500 bg-blue-50'
                        : 'border-gray-200 hover:border-gray-300'
                    }`}
                    onClick={() => handleRecordSelect(record.id, !record.selected)}
                  >
                    <div className="flex items-start space-x-3 w-full min-w-0">
                      <input
                        type="checkbox"
                        checked={record.selected}
                        onChange={(e) => handleRecordSelect(record.id, e.target.checked)}
                        onClick={(e) => e.stopPropagation()}
                        className="w-4 h-4 mt-0.5 shrink-0"
                      />
                      <div className="flex-1 min-w-0">
                        <div className="font-medium truncate">{record.title}</div>
                        <div className="text-sm text-gray-600 truncate">
                          {record.summary}
                        </div>
                        <div className="mt-1">
                          <Space size={[0, 8]} wrap>
                            {record.tags.map(tag => (
                              <Tag key={tag}>
                                {tag}
                              </Tag>
                            ))}
                          </Space>
                        </div>
                      </div>
                    </div>
                  </List.Item>
                )}
              />
            </div>
          </Card>
        </Col>

        <Col xs={24} lg={12}>
          <Card title="AI配置" className="h-full" styles={{ body: { overflow: 'visible' } }}>
            <Form form={form} layout="vertical" className="space-y-4">
              <Form.Item label="选择AI模型">
                <Select
                  value={selectedModel}
                  onChange={setSelectedModel}
                  style={{ width: '100%' }}
                  listHeight={240}
                  popupMatchSelectWidth={false}
                >
                  {modelOptions.map(option => (
                    <Option key={option.value} value={option.value}>
                      <div style={{ maxWidth: 280 }}>
                        <div className="font-medium">{option.label}</div>
                        <div className="text-xs text-gray-500 truncate">{option.description}</div>
                      </div>
                    </Option>
                  ))}
                </Select>
              </Form.Item>

              <Form.Item label="选择模板">
                <Select
                  value={selectedTemplate}
                  onChange={setSelectedTemplate}
                  style={{ width: '100%' }}
                  listHeight={240}
                  popupMatchSelectWidth={false}
                >
                  {templateOptions.map(option => (
                    <Option key={option.value} value={option.value}>
                      <div style={{ maxWidth: 280 }}>
                        <div className="font-medium">{option.label}</div>
                        <div className="text-xs text-gray-500 truncate">{option.description}</div>
                      </div>
                    </Option>
                  ))}
                </Select>
              </Form.Item>

              <Form.Item label="自定义指令（可选）">
                <TextArea
                  value={customInstructions}
                  onChange={(e) => setCustomInstructions(e.target.value)}
                  placeholder="请输入额外的组织指令，如：重点强调某个方面、使用特定的结构等"
                  rows={3}
                  style={{ width: '100%' }}
                />
              </Form.Item>

              <Form.Item className="mb-0">
                <Space>
                  <Button
                    type="primary"
                    icon={<PlayCircleOutlined />}
                    onClick={handleOrganize}
                    loading={isOrganizing}
                    disabled={selectedRecords.length === 0}
                  >
                    {isOrganizing ? '组织中...' : '开始组织'}
                  </Button>

                  {isOrganizing && (
                    <Button
                      icon={<StopOutlined />}
                      onClick={handleStopOrganization}
                    >
                      停止
                    </Button>
                  )}
                </Space>
              </Form.Item>
            </Form>
          </Card>
        </Col>
      </Row>

      {isOrganizing && (
        <Card
          title={
            <div className="flex items-center space-x-2">
              {renderStatusIcon()}
              <span>组织结果 - {renderStatusText()}</span>
            </div>
          }
        >
          <div className="space-y-4">
            <Progress
              percent={Math.round(organizeProgress)}
              status="active"
              strokeColor={{ from: '#108ee9', to: '#87d068' }}
            />
            <div className="text-center text-gray-500 py-8">
              <RobotOutlined className="text-2xl mb-2" />
              <div>正在调用AI模型分析整理您的笔记...</div>
            </div>
          </div>
        </Card>
      )}

      <Alert
        message="使用提示"
        description={
          <ul className="list-disc pl-4 space-y-1">
            <li>选择要整理的记录，支持多选</li>
            <li>选择合适的AI模型和模板来指导整理方向</li>
            <li>可以添加自定义指令来进一步细化整理要求</li>
            <li>AI将分析记录内容，按主题归类后生成结构化文档</li>
            <li>完成后可以复制或下载整理结果</li>
          </ul>
        }
        type="info"
        showIcon
      />
    </div>
  )
}

export default AIOrganize
