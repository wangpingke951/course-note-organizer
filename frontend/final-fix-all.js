#!/usr/bin/env node

/**
 * 综合修复所有TypeScript错误
 * 解决Notification类型、未使用导入、组件缺失等问题
 */

const fs = require('fs')
const path = require('path')

console.log('🔧 开始综合修复所有TypeScript错误...\n')

// 修复记录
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
    
    // 修复1: 添加缺失的导入
    if (!content.includes('CloseOutlined')) {
      content = content.replace(
        "import { PlusOutlined, FileTextOutlined, LinkOutlined, PictureOutlined, AudioOutlined } from '@ant-design/icons'",
        "import { PlusOutlined, FileTextOutlined, LinkOutlined, PictureOutlined, AudioOutlined, CloseOutlined } from '@ant-design/icons'"
      )
    }
    
    // 修复2: 添加Typography导入
    if (!content.includes('Typography')) {
      content = content.replace(
        "import { Card, Button, Modal, message } from 'antd'",
        "import { Card, Button, Modal, message, Typography, FloatButton } from 'antd'"
      )
    }
    
    // 修复3: 添加Title和Paragraph解构
    if (!content.includes('const { Title, Paragraph }')) {
      content = content.replace(
        "import MultiModalInput from '@/components/MultiModalInput'",
        "import MultiModalInput from '@/components/MultiModalInput'\n\nconst { Title, Paragraph } = Typography"
      )
    }
    
    if (content !== originalContent) {
      fs.writeFileSync(filePath, content, 'utf8')
      fixResults.filesFixed++
      fixResults.totalFixes += 3
      fixResults.fixes.push({
        file: filePath,
        fix: '修复QuickAction组件导入问题'
      })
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
    
    // 修复1: 添加缺失的图标导入
    if (!content.includes('SyncOutlined')) {
      content = content.replace(
        "import { RobotOutlined, PauseCircleOutlined } from '@ant-design/icons'",
        "import { RobotOutlined, PauseCircleOutlined, SyncOutlined, CheckCircleOutlined, StopOutlined, PlayCircleOutlined, CopyOutlined, DownloadOutlined } from '@ant-design/icons'"
      )
    }
    
    // 修复2: 添加List组件导入
    if (!content.includes('List')) {
      content = content.replace(
        "import { Card, Button, Space, Tag, Input, Select, Form, message, Row, Col, Alert, Progress, Typography } from 'antd'",
        "import { Card, Button, Space, Tag, Input, Select, Form, message, Row, Col, Alert, Progress, Typography, List } from 'antd'"
      )
    }
    
    // 修复3: 移除未使用的FC导入
    content = content.replace(
      "import React, { useState, useEffect, FC } from 'react'",
      "import React, { useState, useEffect } from 'react'"
    )
    
    // 修复4: 移除未使用的PauseCircleOutlined
    content = content.replace(
      "import { RobotOutlined, PauseCircleOutlined, SyncOutlined, CheckCircleOutlined, StopOutlined, PlayCircleOutlined, CopyOutlined, DownloadOutlined } from '@ant-design/icons'",
      "import { RobotOutlined, SyncOutlined, CheckCircleOutlined, StopOutlined, PlayCircleOutlined, CopyOutlined, DownloadOutlined } from '@ant-design/icons'"
    )
    
    // 修复5: 修复Tag size属性问题
    content = content.replace(
      /size="small"/g,
      ""
    )
    
    // 修复6: 添加参数类型定义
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
      fixResults.totalFixes += 6
      fixResults.fixes.push({
        file: filePath,
        fix: '修复AIOrganize组件导入和类型问题'
      })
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
    
    // 修复1: 移除未使用的FC导入
    content = content.replace(
      "import React, { FC } from 'react'",
      "import React from 'react'"
    )
    
    // 修复2: 移除未使用的addNotification
    content = content.replace(
      "const { addNotification } = useAppStore()",
      ""
    )
    
    // 修复3: 添加缺失的图标导入
    if (!content.includes('BookOutlined')) {
      content = content.replace(
        "import { PlusOutlined, FileTextOutlined, RobotOutlined } from '@ant-design/icons'",
        "import { PlusOutlined, FileTextOutlined, RobotOutlined, BookOutlined, ArrowRightOutlined } from '@ant-design/icons'"
      )
    }
    
    // 修复4: 添加Statistic组件导入
    if (!content.includes('Statistic')) {
      content = content.replace(
        "import { Card, Button, Space, Row, Col, Typography } from 'antd'",
        "import { Card, Button, Space, Row, Col, Typography, Statistic } from 'antd'"
      )
    }
    
    if (content !== originalContent) {
      fs.writeFileSync(filePath, content, 'utf8')
      fixResults.filesFixed++
      fixResults.totalFixes += 4
      fixResults.fixes.push({
        file: filePath,
        fix: '修复Home组件导入和类型问题'
      })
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
    
    // 修复1: 移除未使用的FC导入
    content = content.replace(
      "import React, { useState, useEffect, FC } from 'react'",
      "import React, { useState, useEffect } from 'react'"
    )
    
    if (content !== originalContent) {
      fs.writeFileSync(filePath, content, 'utf8')
      fixResults.filesFixed++
      fixResults.totalFixes += 1
      fixResults.fixes.push({
        file: filePath,
        fix: '修复Notes组件导入问题'
      })
      console.log(`✅ 修复 Notes 组件`)
    }
    
  } catch (error) {
    console.log(`❌ 修复 Notes 失败: ${error.message}`)
  }
}

// 修复Records组件
function fixRecords() {
  const filePath = path.join(__dirname, 'src', 'pages', 'Records', 'index.tsx')
  
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let originalContent = content
    
    // 修复1: 移除未使用的MenuProps导入
    content = content.replace(
      "import type { MenuProps } from 'antd'",
      ""
    )
    
    if (content !== originalContent) {
      fs.writeFileSync(filePath, content, 'utf8')
      fixResults.filesFixed++
      fixResults.totalFixes += 1
      fixResults.fixes.push({
        file: filePath,
        fix: '修复Records组件导入问题'
      })
      console.log(`✅ 修复 Records 组件`)
    }
    
  } catch (error) {
    console.log(`❌ 修复 Records 失败: ${error.message}`)
  }
}

// 修复Settings组件
function fixSettings() {
  const filePath = path.join(__dirname, 'src', 'pages', 'Settings', 'index.tsx')
  
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let originalContent = content
    
    // 修复1: 移除未使用的useState和useEffect导入
    content = content.replace(
      "import React, { useState, useEffect } from 'react'",
      "import React from 'react'"
    )
    
    if (content !== originalContent) {
      fs.writeFileSync(filePath, content, 'utf8')
      fixResults.filesFixed++
      fixResults.totalFixes += 1
      fixResults.fixes.push({
        file: filePath,
        fix: '修复Settings组件导入问题'
      })
      console.log(`✅ 修复 Settings 组件`)
    }
    
  } catch (error) {
    console.log(`❌ 修复 Settings 失败: ${error.message}`)
  }
}

// 主修复函数
function runFixes() {
  console.log('🚀 开始综合修复所有TypeScript错误\n')
  
  fixQuickAction()
  fixAIOrganize()
  fixHome()
  fixNotes()
  fixRecords()
  fixSettings()
  
  // 生成修复报告
  generateFixReport()
}

// 生成修复报告
function generateFixReport() {
  console.log('\n' + '='.repeat(60))
  console.log('📋 综合修复报告')
  console.log('='.repeat(60))
  
  console.log(`\n📊 修复统计:`)
  console.log(`   修复文件数: ${fixResults.filesFixed}`)
  console.log(`   总修复数: ${fixResults.totalFixes}`)
  
  if (fixResults.fixes.length > 0) {
    console.log(`\n🔧 详细修复列表:`)
    fixResults.fixes.forEach((fix, index) => {
      console.log(`\n${index + 1}. ${path.relative(process.cwd(), fix.file)}`)
      console.log(`   修复: ${fix.fix}`)
    })
  } else {
    console.log(`\n🎉 未发现需要修复的问题`)
  }
  
  console.log(`\n🔍 推荐的下一步验证:`)
  console.log(`   1. 运行TypeScript类型检查: npx tsc --noEmit`)
  console.log(`   2. 运行ESLint代码质量检查: npx eslint src/`)
  console.log(`   3. 运行构建测试: npm run build`)
}

// 运行修复
runFixes()