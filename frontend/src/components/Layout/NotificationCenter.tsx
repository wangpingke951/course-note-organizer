import React from 'react'
import { Badge, Button, Dropdown } from 'antd'
import { BellOutlined, CheckCircleOutlined, CloseCircleOutlined, ExclamationCircleOutlined, InfoCircleOutlined } from '@ant-design/icons'
import dayjs from 'dayjs'
import relativeTime from 'dayjs/plugin/relativeTime'
import { useAppStore } from '@/stores/appStore'

dayjs.extend(relativeTime)


const NotificationCenter: React.FC = () => {
  const { notifications, removeNotification, clearNotifications } = useAppStore()

  const getNotificationIcon = (type: string) => {
    switch (type) {
      case 'success':
        return <CheckCircleOutlined className="text-success-500" />
      case 'error':
        return <CloseCircleOutlined className="text-error-500" />
      case 'warning':
        return <ExclamationCircleOutlined className="text-warning-500" />
      case 'info':
      default:
        return <InfoCircleOutlined className="text-primary-500" />
    }
  }

  const dropdownContent = (
    <div className="w-80 bg-white dark:bg-gray-800 rounded-lg shadow-lg">
      <div className="flex justify-between items-center p-4 border-b border-gray-200 dark:border-gray-700">
        <span className="font-medium text-gray-800 dark:text-gray-100">通知中心</span>
        {notifications.length > 0 && (
          <Button type="link" size="small" onClick={clearNotifications}>
            全部清除
          </Button>
        )}
      </div>

      {notifications.length === 0 ? (
        <div className="p-8 text-center text-gray-500 dark:text-gray-400">
          <BellOutlined className="text-2xl mb-2" />
          <div>暂无通知</div>
        </div>
      ) : (
        <div className="max-h-80 overflow-y-auto">
          {notifications.slice(0, 5).map((item) => (
            <div
              key={item.id}
              className="px-4 py-3 border-b border-gray-100 dark:border-gray-700 last:border-b-0 flex items-start gap-2 hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer"
              onClick={() => removeNotification(item.id)}
            >
              <span className="mt-0.5">{getNotificationIcon(item.type)}</span>
              <div className="flex-1">
                <div className="text-sm font-medium text-gray-800 dark:text-gray-100">{item.title}</div>
                <div className="text-xs text-gray-600 dark:text-gray-300">
                  {item.message}
                </div>
                <div className="text-xs text-gray-400 dark:text-gray-400 mt-1">
                  {dayjs(item.timestamp).fromNow()}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {notifications.length > 5 && (
        <div className="p-2 text-center border-t border-gray-200 dark:border-gray-700">
          <span className="text-xs text-gray-500 dark:text-gray-400">
            还有 {notifications.length - 5} 条通知未显示
          </span>
        </div>
      )}
    </div>
  )

  return (
    <Dropdown
      popupRender={() => dropdownContent}
      trigger={['click']}
      placement="bottomRight"
    >
      <Badge count={notifications.length} size="small">
        <Button
          type="text"
          icon={<BellOutlined />}
          className="text-lg"
        />
      </Badge>
    </Dropdown>
  )
}

export default NotificationCenter