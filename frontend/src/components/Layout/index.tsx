import React, { useState, useEffect } from 'react'
import { Button, Space, Dropdown, Layout as AntLayout, Menu, Avatar } from 'antd'
import { FileTextOutlined, SettingOutlined, UserOutlined, RobotOutlined, MenuFoldOutlined, MenuUnfoldOutlined, BookOutlined, LogoutOutlined, BulbFilled, BulbOutlined, TagOutlined, SyncOutlined } from '@ant-design/icons'
import { useAppStore } from '@/stores/appStore'
import { useNavigate, useLocation } from 'react-router-dom'
import NotificationCenter from './NotificationCenter'

const { Header, Sider, Content } = AntLayout

interface LayoutProps {
  children: React.ReactNode
}

const Layout: React.FC<LayoutProps> = ({ children }) => {
  const [collapsed, setCollapsed] = useState(false)
  const navigate = useNavigate()
  const location = useLocation()
  const { darkMode, setDarkMode, currentUser, setCurrentUser } = useAppStore()

  // 同步 darkMode 到 <html> 元素的 dark class，使 Tailwind dark: 类生效
  useEffect(() => {
    if (darkMode) {
      document.documentElement.classList.add('dark')
    } else {
      document.documentElement.classList.remove('dark')
    }
  }, [darkMode])

  const menuItems = [
    { key: '/records', icon: <FileTextOutlined />, label: '碎片记录' },
    { key: '/notes', icon: <BookOutlined />, label: '我的笔记' },
    { key: '/tags', icon: <TagOutlined />, label: '标签管理' },
    { key: '/ai-organize', icon: <RobotOutlined />, label: 'AI 整理' },
    { key: '/sync', icon: <SyncOutlined />, label: '同步备份' },
    { key: '/settings', icon: <SettingOutlined />, label: '系统设置' },
  ]

  const userMenuItems = [
    { key: 'profile', icon: <UserOutlined />, label: '个人资料' },
    { key: 'logout', icon: <LogoutOutlined />, label: '退出登录', danger: true },
  ]

  const handleMenuClick = ({ key }: { key: string }) => navigate(key)

  const handleUserMenuClick = ({ key }: { key: string }) => {
    if (key === 'logout') {
      setCurrentUser(null)
      navigate('/home')
    }
  }

  return (
    <AntLayout className="h-screen" style={{ background: '#fbfbfd' }}>
      <Sider
        trigger={null}
        collapsible
        collapsed={collapsed}
        width={220}
        collapsedWidth={64}
        style={{
          background: '#ffffff',
          borderRight: 'none',
          boxShadow: '1px 0 0 rgba(0,0,0,0.04)',
        }}
      >
        {/* Logo 区域 */}
        <div className="flex items-center justify-center h-[56px]" style={{ borderBottom: '1px solid rgba(0,0,0,0.04)' }}>
          <div className="flex items-center gap-2.5">
            <div style={{
              width: 28,
              height: 28,
              borderRadius: 7,
              background: 'linear-gradient(135deg, #0071e3, #0a84ff)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: '#fff',
              fontSize: 14,
              fontWeight: 600,
            }}>
              N
            </div>
            {!collapsed && (
              <span style={{ fontSize: 16, fontWeight: 600, letterSpacing: '-0.025em', color: '#1d1d1f' }}>
                笔记整理
              </span>
            )}
          </div>
        </div>

        {/* 菜单 */}
        <Menu
          mode="inline"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={handleMenuClick}
          style={{
            border: 'none',
            padding: '8px 8px',
            background: 'transparent',
          }}
        />
      </Sider>

      <AntLayout style={{ background: '#fbfbfd' }}>
        {/* 顶栏 — Apple 玻璃拟态 */}
        <Header
          className="apple-glass"
          style={{
            height: 56,
            padding: '0 24px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            borderBottom: '1px solid rgba(0,0,0,0.06)',
            position: 'sticky',
            top: 0,
            zIndex: 10,
          }}
        >
          <div className="flex items-center gap-3">
            <Button
              type="text"
              icon={collapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
              onClick={() => setCollapsed(!collapsed)}
              style={{ fontSize: 18, color: '#86868b' }}
            />
            <span style={{ fontSize: 17, fontWeight: 600, letterSpacing: '-0.02em', color: '#1d1d1f' }}>
              {menuItems.find(item => item.key === location.pathname)?.label || '首页'}
            </span>
          </div>

          <div className="flex items-center gap-3">
            <Button
              type="text"
              icon={darkMode ? <BulbFilled /> : <BulbOutlined />}
              onClick={() => setDarkMode(!darkMode)}
              style={{ fontSize: 18, color: '#86868b' }}
            />
            <NotificationCenter />
            <Dropdown
              menu={{ items: userMenuItems, onClick: handleUserMenuClick }}
              placement="bottomRight"
            >
              <Space className="cursor-pointer" style={{ gap: 8 }}>
                <Avatar
                  size={30}
                  icon={<UserOutlined />}
                  style={{ background: 'linear-gradient(135deg, #0071e3, #0a84ff)', cursor: 'pointer' }}
                />
                <span style={{ fontSize: 14, color: '#1d1d1f', fontWeight: 500 }}>
                  {currentUser?.username || '用户'}
                </span>
              </Space>
            </Dropdown>
          </div>
        </Header>

        {/* 内容区域 */}
        <Content
          style={{
            overflow: 'auto',
            padding: '32px 40px',
            maxWidth: 1200,
            margin: '0 auto',
            width: '100%',
          }}
          className="apple-fade-in"
        >
          {children}
        </Content>
      </AntLayout>
    </AntLayout>
  )
}

export default Layout
