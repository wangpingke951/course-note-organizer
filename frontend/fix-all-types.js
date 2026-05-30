#!/usr/bin/env node

/**
 * 全面修复所有TypeScript错误
 */

const fs = require('fs')
const path = require('path')

console.log('🔧 全面修复所有TypeScript错误...\n')

let fixResults = { filesFixed: 0, totalFixes: 0, fixes: [] }

// 1. 修复App.tsx
function fixApp() {
  const filePath = path.join(__dirname, 'src', 'App.tsx')
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let original = content
    
    // 移除未使用的FC
    content = content.replace("import React, { FC } from 'react'", "import React from 'react'")
    
    // 添加Navigate导入
    if (!content.includes('Navigate')) {
      content = content.replace(
        "import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'",
        "import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'"
      )
    }
    
    if (content !== original) {
      fs.writeFileSync(filePath, content)
      fixResults.filesFixed++
      fixResults.totalFixes += 2
      console.log('✅ 修复 App.tsx')
    }
  } catch (e) { console.log('❌ App:', e.message) }
}

// 2. 修复Layout组件
function fixLayout() {
  const filePath = path.join(__dirname, 'src', 'components', 'Layout', 'index.tsx')
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let original = content
    
    // 移除未使用的FC
    content = content.replace("import React, { useState, FC } from 'react'", "import React, { useState } from 'react'")
    
    // 添加theme导入
    if (!content.includes('theme')) {
      content = content.replace(
        "import { ConfigProvider, theme } from 'antd'",
        "import { ConfigProvider, theme } from 'antd'"
      )
    }
    
    // 添加缺失的图标
    if (!content.includes('HomeOutlined')) {
      content = content.replace(
        "import { FileTextOutlined, SettingOutlined, UserOutlined, RobotOutlined, MenuFoldOutlined, MenuUnfoldOutlined } from '@ant-design/icons'",
        "import { FileTextOutlined, SettingOutlined, UserOutlined, RobotOutlined, MenuFoldOutlined, MenuUnfoldOutlined, HomeOutlined, BookOutlined, LogoutOutlined, BulbFilled, BulbOutlined } from '@ant-design/icons'"
      )
    }
    
    // 移除未使用的sidebarCollapsed
    content = content.replace(
      /const \[sidebarCollapsed, setSidebarCollapsed\] = useState<boolean>\(false\)/,
      ""
    )
    
    // 添加NotificationCenter导入
    if (!content.includes('NotificationCenter')) {
      content = content.replace(
        "import QuickAction from '@/components/QuickAction'",
        "import QuickAction from '@/components/QuickAction'\nimport NotificationCenter from './NotificationCenter'"
      )
    }
    
    // 添加Avatar导入
    if (!content.includes('Avatar')) {
      content = content.replace(
        "import { Button, Space, Dropdown, Layout as AntLayout, Menu } from 'antd'",
        "import { Button, Space, Dropdown, Layout as AntLayout, Menu, Avatar } from 'antd'"
      )
    }
    
    if (content !== original) {
      fs.writeFileSync(filePath, content)
      fixResults.filesFixed++
      fixResults.totalFixes += 5
      console.log('✅ 修复 Layout/index.tsx')
    }
  } catch (e) { console.log('❌ Layout:', e.message) }
}

// 3. 修复NotificationCenter
function fixNotificationCenter() {
  const filePath = path.join(__dirname, 'src', 'components', 'Layout', 'NotificationCenter.tsx')
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let original = content
    
    // 修复React导入
    content = content.replace(
      "import { React, FC } from 'react'",
      "import React from 'react'"
    )
    
    // 修复dayjs导入
    content = content.replace(
      "import { dayjs } from 'dayjs'",
      "import dayjs from 'dayjs'"
    )
    
    // 移除未使用的导入
    content = content.replace(
      "import { Card, Button, List, Badge } from 'antd'",
      "import { List, Badge } from 'antd'"
    )
    
    content = content.replace(
      "import { DeleteOutlined } from '@ant-design/icons'",
      "import { DeleteOutlined, BellOutlined, CheckCircleOutlined, CloseCircleOutlined, ExclamationCircleOutlined, InfoCircleOutlined } from '@ant-design/icons'"
    )
    
    // 移除未使用的message
    content = content.replace(
      "import { Card, Button, List, Badge, message } from 'antd'",
      "import { Card, Button, List, Badge } from 'antd'"
    )
    
    if (content !== original) {
      fs.writeFileSync(filePath, content)
      fixResults.filesFixed++
      fixResults.totalFixes += 5
      console.log('✅ 修复 NotificationCenter.tsx')
    }
  } catch (e) { console.log('❌ NotificationCenter:', e.message) }
}

// 4. 修复QuickAction
function fixQuickAction() {
  const filePath = path.join(__dirname, 'src', 'components', 'QuickAction', 'index.tsx')
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let original = content
    
    // 修复Notification调用 - 需要添加id和timestamp
    content = content.replace(
      /addNotification\(\{[^}]*type:\s*['"](?:success|info|error|warning)['"][^}]*\}\)/g,
      (match) => {
        if (!match.includes('id:') && !match.includes('timestamp:')) {
          return match.replace(
            'addNotification({',
            'addNotification({\n    id: Math.random().toString(36).substr(2, 9),\n    timestamp: Date.now(),'
          )
        }
        return match
      }
    )
    
    if (content !== original) {
      fs.writeFileSync(filePath, content)
      fixResults.filesFixed++
      fixResults.totalFixes += 1
      console.log('✅ 修复 QuickAction')
    }
  } catch (e) { console.log('❌ QuickAction:', e.message) }
}

// 5. 修复AIOrganize
function fixAIOrganize() {
  const filePath = path.join(__dirname, 'src', 'pages', 'AIOrganize', 'index.tsx')
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let original = content
    
    // 修复Notification调用
    content = content.replace(
      /addNotification\(\{[^}]*type:\s*['"](?:success|info|error|warning)['"][^}]*\}\)/g,
      (match) => {
        if (!match.includes('id:') && !match.includes('timestamp:')) {
          return match.replace(
            'addNotification({',
            'addNotification({\n        id: Math.random().toString(36).substr(2, 9),\n        timestamp: Date.now(),'
          )
        }
        return match
      }
    )
    
    if (content !== original) {
      fs.writeFileSync(filePath, content)
      fixResults.filesFixed++
      fixResults.totalFixes += 1
      console.log('✅ 修复 AIOrganize')
    }
  } catch (e) { console.log('❌ AIOrganize:', e.message) }
}

// 6. 修复Notes
function fixNotes() {
  const filePath = path.join(__dirname, 'src', 'pages', 'Notes', 'index.tsx')
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let original = content
    
    // 修复Notification调用
    content = content.replace(
      /addNotification\(\{[^}]*type:\s*['"](?:success|info|error|warning)['"][^}]*\}\)/g,
      (match) => {
        if (!match.includes('id:') && !match.includes('timestamp:')) {
          return match.replace(
            'addNotification({',
            'addNotification({\n          id: Math.random().toString(36).substr(2, 9),\n          timestamp: Date.now(),'
          )
        }
        return match
      }
    )
    
    if (content !== original) {
      fs.writeFileSync(filePath, content)
      fixResults.filesFixed++
      fixResults.totalFixes += 1
      console.log('✅ 修复 Notes')
    }
  } catch (e) { console.log('❌ Notes:', e.message) }
}

// 运行所有修复
fixApp()
fixLayout()
fixNotificationCenter()
fixQuickAction()
fixAIOrganize()
fixNotes()

console.log('\n' + '='.repeat(50))
console.log('📊 修复统计:', fixResults.filesFixed, '文件,', fixResults.totalFixes, '处修复')
console.log('运行 npm run build 验证')