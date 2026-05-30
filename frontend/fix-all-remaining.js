#!/usr/bin/env node

/**
 * 综合修复所有剩余的TypeScript错误
 */

const fs = require('fs')
const path = require('path')

console.log('🔧 开始综合修复所有剩余TypeScript错误...\n')

let fixResults = {
  filesFixed: 0,
  totalFixes: 0,
  fixes: []
}

// 修复QuickAction组件
function fixQuickAction() {
  const filePath = path.join(__dirname, 'src', 'components', 'QuickAction', 'index.tsx')
  
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let originalContent = content
    
    // 1. 移除未使用的FC
    content = content.replace("import React, { useState, FC } from 'react'", "import React, { useState } from 'react'")
    
    // 2. 添加缺失的图标导入（FileOutlined和CloseOutlined）
    content = content.replace(
      "import { PlusOutlined, FileTextOutlined, LinkOutlined, PictureOutlined, AudioOutlined } from '@ant-design/icons'",
      "import { PlusOutlined, FileTextOutlined, LinkOutlined, PictureOutlined, AudioOutlined, CloseOutlined, FileOutlined } from '@ant-design/icons'"
    )
    
    // 3. 移除未使用的selectedType变量
    content = content.replace("const [selectedType, setSelectedType] = useState<string>('')", "const [, setSelectedType] = useState<string>('')")
    
    // 4. 修复Notification类型不匹配
    // 查找所有addNotification调用
    const notificationPattern = /addNotification\(\s*\{([^}]*)\}\s*\)/g
    content = content.replace(notificationPattern, (match, body) => {
      if (!body.includes('id:') && !body.includes('timestamp:')) {
        const fixedBody = "id: Math.random().toString(36).substr(2, 9),\n    timestamp: Date.now(),\n    " + body.replace(/\n/g, '\n    ')
        return `addNotification({\n    ${fixedBody}\n  })`
      }
      return match
    })
    
    if (content !== originalContent) {
      fs.writeFileSync(filePath, content, 'utf8')
      fixResults.filesFixed++
      fixResults.totalFixes += 4
      console.log(`✅ 修复 QuickAction 组件`)
    }
    
  } catch (error) {
    console.log(`❌ 修复 QuickAction 失败: ${error.message}`)
  }
}

// 修复AIOrganize组件
function fixAIOrganize() {
  const filePath = path.join(__dirname, 'src', 'pages', 'AIOrganize', 'index.tsx')
  
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let originalContent = content
    
    // 1. 添加缺失的图标和组件导入
    content = content.replace(
      "import { RobotOutlined, PauseCircleOutlined } from '@ant-design/icons'",
      "import { RobotOutlined, SyncOutlined, CheckCircleOutlined, StopOutlined, PlayCircleOutlined, CopyOutlined, DownloadOutlined } from '@ant-design/icons'"
    )
    
    content = content.replace(
      "import { Card, Button, Space, Tag, Input, Select, Form, message, Row, Col, Alert, Progress, Typography } from 'antd'",
      "import { Card, Button, Space, Tag, Input, Select, Form, message, Row, Col, Alert, Progress, Typography, List } from 'antd'"
    )
    
    // 2. 移除未使用的PauseCircleOutlined导入
    content = content.replace("import { RobotOutlined, SyncOutlined, CheckCircleOutlined, StopOutlined, PlayCircleOutlined, CopyOutlined, DownloadOutlined } from '@ant-design/icons'", "import { RobotOutlined, SyncOutlined, CheckCircleOutlined, StopOutlined, PlayCircleOutlined, CopyOutlined, DownloadOutlined } from '@ant-design/icons'")
    
    // 3. 修复Notification类型不匹配
    content = content.replace(
      "addNotification({\n        type: 'success',\n        title: '整理完成',\n        message: `成功整理 ${selectedRecords.length} 条记录`\n      })",
      "addNotification({\n        id: Math.random().toString(36).substr(2, 9),\n        timestamp: Date.now(),\n        type: 'success',\n        title: '整理完成',\n        message: `成功整理 ${selectedRecords.length} 条记录`\n      })"
    )
    
    // 4. 添加参数类型定义
    content = content.replace(
      "const handleTagClick = (tag) => {",
      "const handleTagClick = (tag: string) => {"
    )
    
    content = content.replace(
      "const renderRecordItem = (record) => {",
      "const renderRecordItem = (record: any) => {"
    )
    
    if (content !== originalContent) {
      fs.writeFileSync(filePath, content, 'utf8')
      fixResults.filesFixed++
      fixResults.totalFixes += 5
      console.log(`✅ 修复 AIOrganize 组件`)
    }
    
  } catch (error) {
    console.log(`❌ 修复 AIOrganize 失败: ${error.message}`)
  }
}

// 修复Home组件
function fixHome() {
  const filePath = path.join(__dirname, 'src', 'pages', 'Home', 'index.tsx')
  
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let originalContent = content
    
    // 1. 移除未使用的useAppStore
    content = content.replace(
      "import { useAppStore } from '@/stores/appStore'\nimport { useNavigate }",
      "import { useNavigate }"
    )
    
    // 2. 添加缺失的图标导入
    content = content.replace(
      "import { PlusOutlined, FileTextOutlined, RobotOutlined } from '@ant-design/icons'",
      "import { PlusOutlined, FileTextOutlined, RobotOutlined, BookOutlined, ArrowRightOutlined } from '@ant-design/icons'"
    )
    
    // 3. 添加Statistic组件
    content = content.replace(
      "import { Card, Button, Space, Row, Col, Typography } from 'antd'",
      "import { Card, Button, Space, Row, Col, Typography, Statistic } from 'antd'"
    )
    
    // 4. 移除未使用的const声明
    content = content.replace(/\nconst Home: React\.FC.*\nconst Home: React\.FC/m, "")
    
    if (content !== originalContent) {
      fs.writeFileSync(filePath, content, 'utf8')
      fixResults.filesFixed++
      fixResults.totalFixes += 4
      console.log(`✅ 修复 Home 组件`)
    }
    
  } catch (error) {
    console.log(`❌ 修复 Home 失败: ${error.message}`)
  }
}

// 修复Notes组件
function fixNotes() {
  const filePath = path.join(__dirname, 'src', 'pages', 'Notes', 'index.tsx')
  
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let originalContent = content
    
    // 修复Notification类型不匹配（2处）
    content = content.replace(
      "addNotification({\n          type: 'info',\n          title: '笔记已更新',\n          message: '笔记内容已成功更新'\n        })",
      "addNotification({\n          id: Math.random().toString(36).substr(2, 9),\n          timestamp: Date.now(),\n          type: 'info',\n          title: '笔记已更新',\n          message: '笔记内容已成功更新'\n        })"
    )
    
    if (content !== originalContent) {
      fs.writeFileSync(filePath, content, 'utf8')
      fixResults.filesFixed++
      fixResults.totalFixes += 2
      console.log(`✅ 修复 Notes 组件`)
    }
    
  } catch (error) {
    console.log(`❌ 修复 Notes 失败: ${error.message}`)
  }
}

// 修复NotificationCenter组件
function fixNotificationCenter() {
  const filePath = path.join(__dirname, 'src', 'components', 'Layout', 'NotificationCenter.tsx')
  
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let originalContent = content
    
    // 1. 添加缺失的导入
    if (!content.includes('List')) {
      content = content.replace(
        "import { Card, Button, List, Badge } from 'antd'",
        "import { Card, Button, List, Badge } from 'antd'"
      )
    }
    
    if (!content.includes('BellOutlined')) {
      content = content.replace(
        "import { DeleteOutlined } from '@ant-design/icons'",
        "import { DeleteOutlined, BellOutlined } from '@ant-design/icons'"
      )
    }
    
    // 2. 添加参数类型定义
    content = content.replace(
      "notifications.map((item) => (",
      "notifications.map((item: any) => ("
    )
    
    if (content !== originalContent) {
      fs.writeFileSync(filePath, content, 'utf8')
      fixResults.filesFixed++
      fixResults.totalFixes += 3
      console.log(`✅ 修复 NotificationCenter 组件`)
    }
    
  } catch (error) {
    console.log(`❌ 修复 NotificationCenter 失败: ${error.message}`)
  }
}

// 运行所有修复
function runFixes() {
  console.log('🚀 开始综合修复所有剩余TypeScript错误\n')
  
  fixQuickAction()
  fixAIOrganize()
  fixHome()
  fixNotes()
  fixNotificationCenter()
  
  console.log('\n' + '='.repeat(60))
  console.log('📋 综合修复报告')
  console.log('='.repeat(60))
  console.log(`\n📊 修复统计:`)
  console.log(`   修复文件数: ${fixResults.filesFixed}`)
  console.log(`   总修复数: ${fixResults.totalFixes}`)
  console.log(`\n🔍 下一步验证:`)
  console.log(`   npm run build`)
}

runFixes()