import React, { useState } from 'react'
import { Card, Button, Modal, message, Typography, FloatButton } from 'antd'
import { PlusOutlined, FileTextOutlined, LinkOutlined, PictureOutlined, AudioOutlined, CloseOutlined, FileOutlined } from '@ant-design/icons'
import { useAppStore } from '@/stores/appStore'
import MultiModalInput from '@/components/MultiModalInput'

const { Title, Paragraph } = Typography

const QuickAction: React.FC = () => {
  const [modalVisible, setModalVisible] = useState(false)
  const [multiModalVisible, setMultiModalVisible] = useState(false)
  const [selectedType, setSelectedType] = useState<string>('')
  
  const { addNotification } = useAppStore()

  const quickActions = [
    {
      key: 'text',
      icon: <FileTextOutlined className="text-2xl" />,
      title: '文本输入',
      description: '直接输入文本内容',
      color: '#0ea5e9'
    },
    {
      key: 'url',
      icon: <LinkOutlined className="text-2xl" />,
      title: '网页抓取',
      description: '从URL提取内容',
      color: '#10b981'
    },
    {
      key: 'image',
      icon: <PictureOutlined className="text-2xl" />,
      title: '图片OCR',
      description: '识别图片中的文字',
      color: '#f59e0b'
    },
    {
      key: 'file',
      icon: <FileOutlined className="text-2xl" />,
      title: '文档导入',
      description: '导入PDF、Word等文档',
      color: '#8b5cf6'
    },
    {
      key: 'audio',
      icon: <AudioOutlined className="text-2xl" />,
      title: '语音转写',
      description: '将音频转为文字',
      color: '#ef4444'
    },
    {
      key: 'multimodal',
      icon: <PlusOutlined className="text-2xl" />,
      title: '多模态输入',
      description: '多种输入方式组合',
      color: '#ec4899'
    }
  ]

  const handleQuickAction = (key: string) => {
    setSelectedType(key)
    setModalVisible(false)
    // 所有快速操作都打开多模态输入，并定位到对应 tab
    setMultiModalVisible(true)
  }

  const handleRecordCreated = (newRecord: any) => {
    message.success('记录创建成功')
    addNotification({
      id: Math.random().toString(36).substr(2, 9),
      timestamp: Date.now(),
      type: 'success',
      title: '快速记录',
      message: `通过多模态输入创建了记录: ${newRecord.title}`
    })
    setMultiModalVisible(false)
  }

  const QuickActionModal = () => (
    <Modal
      title={
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <PlusOutlined className="text-primary-500" />
            <span>快速添加记录</span>
          </div>
          <Button 
            type="text" 
            icon={<CloseOutlined />} 
            onClick={() => setModalVisible(false)}
          />
        </div>
      }
      open={modalVisible}
      onCancel={() => setModalVisible(false)}
      footer={null}
      width={800}
    >
      <div className="space-y-6">
        <div>
          <Title level={4}>选择输入方式</Title>
          <Paragraph type="secondary">
            选择最适合您内容的输入方式，系统会自动解析并创建结构化记录
          </Paragraph>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {quickActions.map((action) => (
            <Card
              key={action.key}
              className="cursor-pointer transition-all hover:shadow-lg hover:scale-105"
              onClick={() => handleQuickAction(action.key)}
              bodyStyle={{ padding: '16px' }}
            >
              <div className="text-center space-y-3">
                <div 
                  className="w-12 h-12 mx-auto rounded-full flex items-center justify-center text-white"
                  style={{ backgroundColor: action.color }}
                >
                  {action.icon}
                </div>
                <div>
                  <div className="font-semibold text-gray-800">
                    {action.title}
                  </div>
                  <div className="text-sm text-gray-500 mt-1">
                    {action.description}
                  </div>
                </div>
              </div>
            </Card>
          ))}
        </div>
        
        <div className="text-center text-gray-500 text-sm">
          支持文本、URL、图片、文档、音频等多种输入方式
        </div>
      </div>
    </Modal>
  )

  return (
    <>
      {/* 浮动按钮 */}
      <FloatButton
        icon={<PlusOutlined />}
        type="primary"
        style={{ right: 24, bottom: 24 }}
        onClick={() => setModalVisible(true)}
        tooltip="快速添加记录"
      />
      
      {/* 快速操作模态框 */}
      <QuickActionModal />
      
      {/* 多模态输入模态框 */}
      <MultiModalInput
        visible={multiModalVisible}
        onClose={() => setMultiModalVisible(false)}
        onRecordCreated={handleRecordCreated}
        initialTab={selectedType === 'multimodal' ? undefined : selectedType}
      />
    </>
  )
}

export default QuickAction