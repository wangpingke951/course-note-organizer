
import React from 'react'
import {
  Card,
  Switch,
  Typography,
  App,
  Row,
  Col,
  Form,
  Input,
  InputNumber,
  Button,
  Divider,
  Select,
  Alert,
  Space
} from 'antd'
import { 
  SettingOutlined,
  CloudOutlined,
  ReloadOutlined,
  SaveOutlined,
  UserOutlined,
  ApiOutlined,
  SecurityScanOutlined
} from '@ant-design/icons'
import { useAppStore } from '@/stores/appStore'

const { Title, Paragraph } = Typography
const { Option } = Select

const Settings: React.FC = () => {
  const [form] = Form.useForm()
  const { message } = App.useApp()
  const {
    darkMode,
    setDarkMode,
    selectedModel,
    setSelectedModel,
    selectedTemplate,
    setSelectedTemplate,
    maxTokens,
    setMaxTokens,
    temperature,
    setTemperature,
    apiKeys,
    setApiKey,
    language,
    setLanguage,
    fontSize,
    setFontSize,
    addNotification
  } = useAppStore()

  const modelOptions = [
    { value: 'deepseek-v4-flash', label: 'DeepSeek V4 Flash', apiKeyRequired: true },
    { value: 'deepseek-v4-pro', label: 'DeepSeek V4 Pro', apiKeyRequired: true },
    { value: 'bert', label: 'BERT', apiKeyRequired: false },
    { value: 'zhipu', label: '智谱AI', apiKeyRequired: true },
    { value: 'xinghuo', label: '讯飞星火', apiKeyRequired: true },
    { value: 'wenxin', label: '百度文心一言', apiKeyRequired: true }
  ]

  const templateOptions = [
    { value: 'study_notes', label: '学习笔记' },
    { value: 'algorithm_summary', label: '算法总结' },
    { value: 'concept_notes', label: '概念笔记' },
    { value: 'meeting_minutes', label: '会议纪要' },
    { value: 'research_paper', label: '研究论文' },
    { value: 'default', label: '默认模板' }
  ]

  const handleSaveSettings = async (values: any) => {
    try {
      setSelectedModel(values.aiModel)
      setSelectedTemplate(values.template)
      setMaxTokens(values.maxTokens)
      setTemperature(values.temperature)
      setLanguage(values.language)
      setFontSize(values.fontSize)
      if (values.deepseekApiKey) setApiKey('deepseek', values.deepseekApiKey)
      if (values.zhipuApiKey) setApiKey('zhipu', values.zhipuApiKey)
      if (values.xinghuoApiKey) setApiKey('xinghuo', values.xinghuoApiKey)
      if (values.wenxinApiKey) setApiKey('wenxin', values.wenxinApiKey)

      message.success('设置保存成功')
      addNotification({
        id: Math.random().toString(36).substr(2, 9),
        timestamp: Date.now(),
        type: 'success',
        title: '设置更新',
        message: '应用设置已成功保存'
      })
    } catch (error) {
      message.error('设置保存失败')
    }
  }

  const handleResetSettings = () => {
    setSelectedModel('deepseek-v4-flash')
    setSelectedTemplate('default')
    setMaxTokens(1000)
    setTemperature(0.7)
    setLanguage('zh-CN')
    setFontSize('medium')
    form.resetFields()
    message.info('设置已重置为默认值')
  }

  return (
    <div className="space-y-6">
      <Title level={2}>
        <SettingOutlined className="mr-2" />
        系统设置
      </Title>

      <Form
        form={form}
        layout="vertical"
        initialValues={{
          aiModel: selectedModel,
          template: selectedTemplate,
          maxTokens,
          temperature,
          language,
          fontSize,
          deepseekApiKey: apiKeys.deepseek || '',
          zhipuApiKey: apiKeys.zhipu || '',
          xinghuoApiKey: apiKeys.xinghuo || '',
          wenxinApiKey: apiKeys.wenxin || ''
        }}
      >
        <Row gutter={[16, 16]}>
          {/* 外观设置 */}
          <Col xs={24} lg={12}>
            <Card title={
              <div className="flex items-center space-x-2">
                <UserOutlined />
                <span>外观设置</span>
              </div>
            }>
              <Form.Item label="主题模式">
                <div className="flex justify-between items-center">
                  <span>{darkMode ? '深色模式' : '浅色模式'}</span>
                  <Switch
                    checked={darkMode}
                    onChange={setDarkMode}
                    checkedChildren="深色"
                    unCheckedChildren="浅色"
                  />
                </div>
              </Form.Item>

              <Form.Item name="language" label="界面语言">
                <Select className="w-full">
                  <Option value="zh-CN">简体中文</Option>
                  <Option value="en-US">English</Option>
                </Select>
              </Form.Item>

              <Form.Item name="fontSize" label="字体大小">
                <Select className="w-full">
                  <Option value="small">小</Option>
                  <Option value="medium">中</Option>
                  <Option value="large">大</Option>
                </Select>
              </Form.Item>
            </Card>
          </Col>

          {/* AI设置 */}
          <Col xs={24} lg={12}>
            <Card title={
              <div className="flex items-center space-x-2">
                <ApiOutlined />
                <span>AI设置</span>
              </div>
            }>
              <Form.Item
                name="aiModel"
                label="默认AI模型"
                tooltip="设置默认使用的AI模型"
              >
                <Select className="w-full">
                  {modelOptions.map(option => (
                    <Option key={option.value} value={option.value}>
                      <div>
                        <div className="font-medium">{option.label}</div>
                        {option.apiKeyRequired && (
                          <div className="text-xs text-orange-500">需要API密钥</div>
                        )}
                      </div>
                    </Option>
                  ))}
                </Select>
              </Form.Item>

              <Form.Item
                name="template"
                label="默认模板"
                tooltip="设置默认使用的组织模板"
              >
                <Select className="w-full">
                  {templateOptions.map(option => (
                    <Option key={option.value} value={option.value}>
                      {option.label}
                    </Option>
                  ))}
                </Select>
              </Form.Item>

              <Form.Item
                name="maxTokens"
                label="最大生成长度"
                tooltip="设置AI生成内容的最大长度"
              >
                <Space.Compact className="w-full">
                  <InputNumber className="flex-1" />
                  <span className="ant-input-group-addon">tokens</span>
                </Space.Compact>
              </Form.Item>

              <Form.Item
                name="temperature"
                label="创造性"
                tooltip="控制AI生成内容的创造性程度"
              >
                <InputNumber min={0} max={1} step={0.1} className="w-full" />
              </Form.Item>
            </Card>
          </Col>
        </Row>

        {/* API密钥设置 */}
        <Card className="mt-4" title={
          <div className="flex items-center space-x-2">
            <SecurityScanOutlined />
            <span>API密钥设置</span>
          </div>
        }>
          <Alert
            message="安全提示"
            description="请妥善保管您的API密钥，不要泄露给他人。建议定期更换密钥以确保安全。"
            type="warning"
            showIcon
            className="mb-4"
          />

          <Row gutter={16}>
            <Col xs={24} md={12}>
              <Form.Item name="deepseekApiKey" label="DeepSeek API密钥">
                <Input.Password placeholder="请输入DeepSeek API密钥" />
              </Form.Item>
            </Col>
            <Col xs={24} md={12}>
              <Form.Item name="zhipuApiKey" label="智谱AI API密钥">
                <Input.Password placeholder="请输入智谱AI API密钥" />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col xs={24} md={12}>
              <Form.Item name="xinghuoApiKey" label="讯飞星火 API密钥">
                <Input.Password placeholder="请输入讯飞星火 API密钥" />
              </Form.Item>
            </Col>
            <Col xs={24} md={12}>
              <Form.Item name="wenxinApiKey" label="百度文心一言 API密钥">
                <Input.Password placeholder="请输入百度文心一言 API密钥" />
              </Form.Item>
            </Col>
          </Row>
        </Card>
      </Form>

      {/* 数据管理 */}
      <Card title={
        <div className="flex items-center space-x-2">
          <CloudOutlined />
          <span>数据管理</span>
        </div>
      }>
        <Row gutter={16}>
          <Col xs={24} md={8}>
            <Card size="small" className="text-center">
              <div className="text-2xl font-bold text-primary-500">156</div>
              <div className="text-gray-500">总记录数</div>
            </Card>
          </Col>
          <Col xs={24} md={8}>
            <Card size="small" className="text-center">
              <div className="text-2xl font-bold text-success-500">23</div>
              <div className="text-gray-500">总笔记数</div>
            </Card>
          </Col>
          <Col xs={24} md={8}>
            <Card size="small" className="text-center">
              <div className="text-2xl font-bold text-warning-500">42</div>
              <div className="text-gray-500">AI使用次数</div>
            </Card>
          </Col>
        </Row>
        
        <Divider />
        
        <div className="space-y-4">
          <Button type="primary" ghost block>
            备份数据
          </Button>
          <Button type="default" ghost block>
            恢复数据
          </Button>
          <Button type="default" danger ghost block>
            清空所有数据
          </Button>
        </div>
      </Card>

      {/* 操作按钮 */}
      <Card>
        <div className="flex justify-end space-x-4">
          <Button 
            icon={<ReloadOutlined />}
            onClick={handleResetSettings}
          >
            重置设置
          </Button>
          <Button 
            type="primary" 
            icon={<SaveOutlined />}
            onClick={() => form.validateFields().then(handleSaveSettings)}
          >
            保存设置
          </Button>
        </div>
      </Card>

      {/* 关于信息 */}
      <Card title="关于">
        <div className="space-y-2">
          <Paragraph>
            <strong>应用名称：</strong>课程笔记自动整理系统
          </Paragraph>
          <Paragraph>
            <strong>版本：</strong>v1.0.0
          </Paragraph>
          <Paragraph>
            <strong>描述：</strong>基于AI的智能笔记整理工具，帮助用户高效管理学习记录
          </Paragraph>
          <Paragraph>
            <strong>技术栈：</strong>Electron + React + TypeScript + FastAPI + SQLite
          </Paragraph>
          <Paragraph>
            <strong>开发者：</strong>王平科
          </Paragraph>
        </div>
      </Card>
    </div>
  )
}

export default Settings