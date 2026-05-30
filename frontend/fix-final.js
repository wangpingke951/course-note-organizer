#!/usr/bin/env node

/**
 * 全面修复所有TypeScript错误 - 最终版本
 */

const fs = require('fs')
const path = require('path')

console.log('🔧 开始最终全面修复...\n')

let fixResults = { filesFixed: 0, totalFixes: 0 }

// 1. 修复QuickAction - Notification问题
function fixQuickAction() {
  const filePath = path.join(__dirname, 'src', 'components', 'QuickAction', 'index.tsx')
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let original = content
    
    // 修复Notification调用
    content = content.replace(
      'addNotification({\n        type: \'info\',',
      'addNotification({\n        id: Math.random().toString(36).substr(2, 9),\n        timestamp: Date.now(),\n        type: \'info\','
    )
    content = content.replace(
      'addNotification({\n        type: \'success\',',
      'addNotification({\n        id: Math.random().toString(36).substr(2, 9),\n        timestamp: Date.now(),\n        type: \'success\','
    )
    
    if (content !== original) {
      fs.writeFileSync(filePath, content)
      fixResults.filesFixed++
      fixResults.totalFixes++
      console.log('✅ QuickAction')
    }
  } catch (e) { console.log('❌ QuickAction:', e.message) }
}

// 2. 修复AIOrganize - Notification问题
function fixAIOrganize() {
  const filePath = path.join(__dirname, 'src', 'pages', 'AIOrganize', 'index.tsx')
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let original = content
    
    content = content.replace(
      'addNotification({\n        type: \'success\',',
      'addNotification({\n        id: Math.random().toString(36).substr(2, 9),\n        timestamp: Date.now(),\n        type: \'success\','
    )
    
    if (content !== original) {
      fs.writeFileSync(filePath, content)
      fixResults.filesFixed++
      fixResults.totalFixes++
      console.log('✅ AIOrganize')
    }
  } catch (e) { console.log('❌ AIOrganize:', e.message) }
}

// 3. 修复Notes - Notification问题
function fixNotes() {
  const filePath = path.join(__dirname, 'src', 'pages', 'Notes', 'index.tsx')
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let original = content
    
    content = content.replace(
      'addNotification({\n          type: \'info\',',
      'addNotification({\n          id: Math.random().toString(36).substr(2, 9),\n          timestamp: Date.now(),\n          type: \'info\','
    )
    
    if (content !== original) {
      fs.writeFileSync(filePath, content)
      fixResults.filesFixed++
      fixResults.totalFixes++
      console.log('✅ Notes')
    }
  } catch (e) { console.log('❌ Notes:', e.message) }
}

// 4. 修复NotificationCenter
function fixNotificationCenter() {
  const filePath = path.join(__dirname, 'src', 'components', 'Layout', 'NotificationCenter.tsx')
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let original = content
    
    // 完整重写导入部分
    const newImports = `import React from 'react'
import { List, Badge } from 'antd'
import { DeleteOutlined, BellOutlined, CheckCircleOutlined, CloseCircleOutlined, ExclamationCircleOutlined, InfoCircleOutlined } from '@ant-design/icons'
import dayjs from 'dayjs'
import relativeTime from 'dayjs/plugin/relativeTime'
import { useAppStore } from '@/stores/appStore'

dayjs.extend(relativeTime)

const { Title } = Typography`

    content = content.replace(
      /import[\s\S]*?useAppStore[\s\S]*?'@\/stores\/appStore'/,
      newImports
    )
    
    // 移除未使用的message
    content = content.replace(
      /import \{ List, Badge \} from 'antd'/,
      "import { List, Badge } from 'antd'"
    )
    
    // 添加参数类型
    content = content.replace(
      'notifications.map((item)',
      'notifications.map((item: any)'
    )
    
    // 修复fromNow问题
    content = content.replace(
      'item.timestamp.fromNow()',
      'dayjs(item.timestamp).fromNow()'
    )
    
    if (content !== original) {
      fs.writeFileSync(filePath, content)
      fixResults.filesFixed++
      fixResults.totalFixes += 3
      console.log('✅ NotificationCenter')
    }
  } catch (e) { console.log('❌ NotificationCenter:', e.message) }
}

// 5. 修复Layout
function fixLayout() {
  const filePath = path.join(__dirname, 'src', 'components', 'Layout', 'index.tsx')
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let original = content
    
    // 移除未使用的解构
    content = content.replace(
      'const { Header, Sider, Content } = AntLayout\nconst { defaultAlgorithm, darkAlgorithm } = theme',
      'const { Header, Sider, Content } = AntLayout'
    )
    
    // 添加theme的算法
    content = content.replace(
      "import { Button, Space, Dropdown, Layout as AntLayout, Menu, Avatar, theme } from 'antd'",
      "import { Button, Space, Dropdown, Layout as AntLayout, Menu, Avatar } from 'antd'"
    )
    
    if (content !== original) {
      fs.writeFileSync(filePath, content)
      fixResults.filesFixed++
      fixResults.totalFixes += 2
      console.log('✅ Layout')
    }
  } catch (e) { console.log('❌ Layout:', e.message) }
}

// 6. 修复App
function fixApp() {
  const filePath = path.join(__dirname, 'src', 'App.tsx')
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let original = content
    
    // 移除未使用的React导入
    content = content.replace(
      "import React from 'react'",
      ""
    )
    
    if (content !== original) {
      fs.writeFileSync(filePath, content)
      fixResults.filesFixed++
      fixResults.totalFixes++
      console.log('✅ App')
    }
  } catch (e) { console.log('❌ App:', e.message) }
}

fixQuickAction()
fixAIOrganize()
fixNotes()
fixNotificationCenter()
fixLayout()
fixApp()

console.log('\n' + '='.repeat(50))
console.log('📊 修复统计:', fixResults.filesFixed, '文件,', fixResults.totalFixes, '处修复')
console.log('运行 npm run build 验证')