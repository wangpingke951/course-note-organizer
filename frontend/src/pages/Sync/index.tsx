import React, { useState } from 'react'
import { Card, Button, Switch, Space, message, Typography, Progress } from 'antd'
import { SyncOutlined, CloudOutlined, DatabaseOutlined } from '@ant-design/icons'
import { useAppStore } from '@/stores/appStore'

const { Title } = Typography

const Sync: React.FC = () => {
  const [autoSync, setAutoSync] = useState(true)
  const [syncing, setSyncing] = useState(false)
  const [progress, setProgress] = useState(0)
  const { currentUser } = useAppStore()

  const handleSync = () => {
    setSyncing(true)
    setProgress(0)
    
    // 模拟同步过程
    const interval = setInterval(() => {
      setProgress(prev => {
        const newProgress = prev + 10
        if (newProgress >= 100) {
          clearInterval(interval)
          setSyncing(false)
          message.success('同步成功')
        }
        return newProgress
      })
    }, 300)
  }

  return (
    <div className="space-y-6">
      {/* 页面标题 */}
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-800 dark:text-white">同步备份</h1>
      </div>
      
      {/* 同步设置 */}
      <Card>
        <div className="space-y-6">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-lg font-semibold mb-1">自动同步</h3>
              <p className="text-sm text-gray-500 dark:text-gray-400">
                启用后，系统将定期自动同步数据
              </p>
            </div>
            <Switch 
              checked={autoSync} 
              onChange={setAutoSync}
            />
          </div>
          
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-lg font-semibold mb-1">同步目标</h3>
              <p className="text-sm text-gray-500 dark:text-gray-400">
                选择数据同步的目标位置
              </p>
            </div>
            <Space>
              <Button 
                type="default" 
                icon={<CloudOutlined />}
              >
                云存储
              </Button>
              <Button 
                type="default" 
                icon={<DatabaseOutlined />}
              >
                本地备份
              </Button>
            </Space>
          </div>
          
          <div className="mt-8">
            <h3 className="text-lg font-semibold mb-4">手动同步</h3>
            {syncing ? (
              <div className="space-y-4">
                <Progress percent={progress} status="active" />
                <p className="text-sm text-gray-500 dark:text-gray-400 text-center">
                  正在同步数据...
                </p>
              </div>
            ) : (
              <Button 
                type="primary" 
                icon={<SyncOutlined />}
                onClick={handleSync}
                className="w-full"
              >
                立即同步
              </Button>
            )}
          </div>
          
          <div className="mt-4">
            <h4 className="text-sm font-medium text-gray-500 dark:text-gray-400 mb-2">
              同步状态
            </h4>
            <p className="text-sm text-gray-600 dark:text-gray-300">
              ✓ 上次同步: 2026-04-17 10:00:00
            </p>
            <p className="text-sm text-gray-600 dark:text-gray-300">
              ✓ 数据总量: 128 条记录
            </p>
          </div>
        </div>
      </Card>
      
      {/* 底部用户信息 */}
      <div className="flex items-center justify-between mt-8 pt-4 border-t border-gray-200 dark:border-gray-700">
        <div className="flex items-center space-x-2">
          <span className="text-sm text-gray-600 dark:text-gray-300">
            用户: {currentUser?.username || '用户'}
          </span>
        </div>
        <div className="flex items-center space-x-2">
          <span className="text-sm text-gray-500 dark:text-gray-400">
            ✓ 已同步
          </span>
        </div>
      </div>
    </div>
  )
}

export default Sync