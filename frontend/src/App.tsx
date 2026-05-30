import React, { useEffect, useState } from 'react'
import { Spin } from 'antd'
import { ConfigProvider, theme, App as AntApp } from 'antd'
import zhCN from 'antd/locale/zh_CN'
import { useAppStore } from '@/stores/appStore'
import QuickAction from '@/components/QuickAction'
import Layout from '@/components/Layout'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import Home from '@/pages/Home'
import Records from '@/pages/Records'
import Notes from '@/pages/Notes'
import Tags from '@/pages/Tags'
import Sync from '@/pages/Sync'
import AIOrganize from '@/pages/AIOrganize'
import NoteEditor from '@/pages/NoteEditor'
import Settings from '@/pages/Settings'
import { setMessageApi } from '@/utils/antdStatic'

const AppInit: React.FC = () => {
  const { message } = AntApp.useApp()
  useEffect(() => {
    setMessageApi(message)
  }, [message])
  return null
}

const App = () => {
  const { darkMode, setCurrentUser } = useAppStore()
  const [initializing, setInitializing] = useState(true)

  // 自动登录（本地开发环境）
  useEffect(() => {
    const autoLogin = async () => {
      try {
        // 始终重新登录获取新鲜 token，避免使用过期 token
        const response = await fetch('http://localhost:8000/api/v1/auth/login', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            username: 'admin',
            password: 'admin'
          })
        })

        if (response.ok) {
          const data = await response.json()
          // 后端直接返回 {access_token, token_type, user_id, username}
          const newToken = data.access_token
          if (newToken) {
            localStorage.setItem('auth_token', newToken)
            localStorage.setItem('user_info', JSON.stringify({
              id: data.user_id,
              username: data.username
            }))
            setCurrentUser({
              id: data.user_id,
              username: data.username
            })
          }
        }
      } catch (error) {
        console.error('自动登录失败:', error)
      }
      setInitializing(false)
    }

    autoLogin()
  }, [setCurrentUser])

  if (initializing) {
    return (
      <div className="flex items-center justify-center h-screen">
        <Spin size="large">
          <div className="p-8 text-gray-500">正在初始化...</div>
        </Spin>
      </div>
    )
  }

  return (
    <ConfigProvider
      locale={zhCN}
      theme={{
        algorithm: darkMode ? theme.darkAlgorithm : theme.defaultAlgorithm,
        token: {
          colorPrimary: '#0071e3',
          colorSuccess: '#30d158',
          colorWarning: '#ff9f0a',
          colorError: '#ff453a',
          colorInfo: '#0a84ff',
          borderRadius: 10,
          fontFamily: `-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'SF Pro Text', 'Helvetica Neue', sans-serif`,
          fontSize: 15,
          colorBgLayout: '#fbfbfd',
          colorBgContainer: '#ffffff',
          colorText: '#1d1d1f',
          colorTextSecondary: '#86868b',
          colorBorder: 'rgba(0,0,0,0.06)',
          boxShadow: '0 1px 3px rgba(0,0,0,0.04), 0 1px 2px rgba(0,0,0,0.03)',
          boxShadowSecondary: '0 4px 12px rgba(0,0,0,0.06), 0 2px 4px rgba(0,0,0,0.04)',
        },
        components: {
          Layout: {
            bodyBg: '#fbfbfd',
            headerBg: 'rgba(255,255,255,0.8)',
            siderBg: '#ffffff',
          },
          Card: {
            borderRadiusLG: 14,
            paddingLG: 20,
          },
          Menu: {
            itemBorderRadius: 8,
            itemHeight: 44,
          },
          Table: {
            borderRadiusLG: 14,
          },
          Modal: {
            borderRadiusLG: 14,
          },
          Button: {
            borderRadiusLG: 10,
            controlHeight: 36,
            primaryShadow: 'none',
          },
          Input: {
            borderRadius: 10,
            controlHeight: 40,
          },
          Select: {
            borderRadius: 10,
            controlHeight: 40,
          },
          Tag: {
            borderRadius: 6,
          },
        },
      }}
    >
      <AntApp>
        <AppInit />
        <Router>
          <Layout>
            <Routes>
              <Route path="/" element={<Navigate to="/records" replace />} />
              <Route path="/home" element={<Home />} />
              <Route path="/records" element={<Records />} />
              <Route path="/notes" element={<Notes />} />
              <Route path="/tags" element={<Tags />} />
              <Route path="/sync" element={<Sync />} />
              <Route path="/ai-organize" element={<AIOrganize />} />
              <Route path="/note-editor" element={<NoteEditor />} />
              <Route path="/settings" element={<Settings />} />
              <Route path="*" element={<Navigate to="/records" replace />} />
            </Routes>
            <QuickAction />
          </Layout>
        </Router>
      </AntApp>
    </ConfigProvider>
  )
}

export default App