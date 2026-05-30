import React, { useState, useEffect } from 'react'
import { Card, Button, Space, Row, Col, Typography, Statistic, Spin } from 'antd'
import { PlusOutlined, FileTextOutlined, RobotOutlined, BookOutlined, ArrowRightOutlined } from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'
import apiService from '@/services/api'

const { Title, Paragraph } = Typography

interface DashboardData {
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
}

const Home: React.FC = () => {
  const navigate = useNavigate()
  const [dashboard, setDashboard] = useState<DashboardData | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadDashboard()
  }, [])

  const loadDashboard = async () => {
    setLoading(true)
    try {
      const data = await apiService.getDashboard()
      setDashboard(data)
    } catch {
      setDashboard(null)
    } finally {
      setLoading(false)
    }
  }

  const stats = dashboard?.stats ?? {
    totalRecords: 0,
    totalNotes: 0,
    organizedNotes: 0,
    aiUsage: 0,
  }

  const recentActivities = dashboard?.recentActivities ?? []

  const quickActions = [
    {
      title: '添加记录',
      description: '快速添加新的学习记录',
      icon: <PlusOutlined />,
      path: '/records',
      color: '#0ea5e9',
    },
    {
      title: '智能组织',
      description: '使用AI整理笔记',
      icon: <RobotOutlined />,
      path: '/ai-organize',
      color: '#10b981',
    },
    {
      title: '查看笔记',
      description: '浏览已整理的笔记',
      icon: <BookOutlined />,
      path: '/notes',
      color: '#f59e0b',
    },
  ]

  return (
    <Spin spinning={loading}>
      <div className="space-y-6">
        {/* 欢迎区域 */}
        <Card className="bg-gradient-to-r from-primary-50 to-blue-50 dark:from-primary-900 dark:to-blue-900">
          <div className="flex justify-between items-center">
            <div>
              <Title level={2} className="mb-2">
                欢迎使用笔记整理系统
              </Title>
              <Paragraph className="text-lg text-gray-600 dark:text-gray-300">
                基于AI的智能笔记整理工具，帮助您高效管理学习记录
              </Paragraph>
            </div>
            <RobotOutlined className="text-6xl text-primary-500 opacity-20" />
          </div>
        </Card>

        {/* 统计信息 */}
        <Row gutter={[16, 16]}>
          <Col xs={24} sm={12} lg={6}>
            <Card>
              <Statistic
                title="总记录数"
                value={stats.totalRecords}
                prefix={<FileTextOutlined />}
                valueStyle={{ color: '#0ea5e9' }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} lg={6}>
            <Card>
              <Statistic
                title="总笔记数"
                value={stats.totalNotes}
                prefix={<BookOutlined />}
                valueStyle={{ color: '#10b981' }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} lg={6}>
            <Card>
              <Statistic
                title="AI整理笔记"
                value={stats.organizedNotes}
                prefix={<RobotOutlined />}
                valueStyle={{ color: '#f59e0b' }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={12} lg={6}>
            <Card>
              <Statistic
                title="AI使用次数"
                value={stats.aiUsage}
                suffix="次"
                valueStyle={{ color: '#ef4444' }}
              />
            </Card>
          </Col>
        </Row>

        {/* 快速操作 */}
        <Row gutter={[16, 16]}>
          <Col xs={24} lg={16}>
            <Card title="快速操作" className="h-full">
              <Row gutter={[16, 16]}>
                {quickActions.map((action, index) => (
                  <Col xs={24} sm={8} key={index}>
                    <Card
                      className="text-center cursor-pointer hover:shadow-medium transition-shadow"
                      onClick={() => navigate(action.path)}
                    >
                      <div
                        className="w-12 h-12 mx-auto mb-3 rounded-full flex items-center justify-center text-white text-xl"
                        style={{ backgroundColor: action.color }}
                      >
                        {action.icon}
                      </div>
                      <Title level={5} className="mb-1">
                        {action.title}
                      </Title>
                      <Paragraph type="secondary" className="text-sm">
                        {action.description}
                      </Paragraph>
                    </Card>
                  </Col>
                ))}
              </Row>
            </Card>
          </Col>

          <Col xs={24} lg={8}>
            <Card title="最近活动" className="h-full">
              {recentActivities.length === 0 ? (
                <Paragraph type="secondary" className="text-center py-4">
                  暂无活动记录
                </Paragraph>
              ) : (
                <Space direction="vertical" className="w-full">
                  {recentActivities.map((activity) => (
                    <Card key={activity.id} size="small" className="w-full">
                      <div className="flex justify-between items-center">
                        <div>
                          <div className="font-medium truncate max-w-[160px]">{activity.title}</div>
                          <div className="text-sm text-gray-500">
                            {activity.action}
                          </div>
                        </div>
                        <div className="text-xs text-gray-400 whitespace-nowrap ml-2">
                          {activity.time}
                        </div>
                      </div>
                    </Card>
                  ))}
                </Space>
              )}
              <Button
                type="link"
                className="w-full mt-4"
                onClick={() => navigate('/records')}
              >
                查看全部活动 <ArrowRightOutlined />
              </Button>
            </Card>
          </Col>
        </Row>

        {/* 功能提示 */}
        <Row gutter={[16, 16]}>
          <Col xs={24} md={8}>
            <Card className="text-center">
              <FileTextOutlined className="text-3xl text-primary-500 mb-3" />
              <Title level={5}>多模态输入</Title>
              <Paragraph type="secondary">
                支持文本、图片OCR、URL解析、文件导入等多种输入方式
              </Paragraph>
            </Card>
          </Col>
          <Col xs={24} md={8}>
            <Card className="text-center">
              <RobotOutlined className="text-3xl text-success-500 mb-3" />
              <Title level={5}>AI智能组织</Title>
              <Paragraph type="secondary">
                基于深度学习算法，自动整理和分类您的学习笔记
              </Paragraph>
            </Card>
          </Col>
          <Col xs={24} md={8}>
            <Card className="text-center">
              <BookOutlined className="text-3xl text-warning-500 mb-3" />
              <Title level={5}>结构化输出</Title>
              <Paragraph type="secondary">
                生成结构化的学习文档，支持多种模板和导出格式
              </Paragraph>
            </Card>
          </Col>
        </Row>
      </div>
    </Spin>
  )
}

export default Home
