#!/usr/bin/env node

/**
 * 修复所有Notification类型不匹配问题
 * 检查并修复所有addNotification调用的参数类型
 */

const fs = require('fs')
const path = require('path')

console.log('🔧 开始修复所有Notification类型不匹配问题...\n')

// 修复记录
let fixResults = {
  filesFixed: 0,
  totalFixes: 0,
  fixes: []
}

// 修复文件中的Notification调用
function fixNotificationCalls(filePath) {
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let originalContent = content
    
    // 查找所有addNotification调用
    const notificationPattern = /addNotification\(\s*\{[^}]*type\s*:\s*['"]([^'"]+)['"][^}]*\}\s*\)/g
    
    let hasChanges = false
    let match
    
    while ((match = notificationPattern.exec(content)) !== null) {
      const fullMatch = match[0]
      const type = match[1]
      
      // 检查是否缺少id和timestamp属性
      if (!fullMatch.includes('id:') && !fullMatch.includes('timestamp:')) {
        // 修复Notification调用，添加id和timestamp
        const fixedCall = fullMatch.replace(
          /addNotification\(\s*\{/,
          `addNotification({
    id: Math.random().toString(36).substr(2, 9),
    timestamp: Date.now(),`
        )
        
        content = content.replace(fullMatch, fixedCall)
        hasChanges = true
        fixResults.totalFixes++
        
        console.log(`   ⚠️  修复Notification调用: ${type}`)
      }
    }
    
    if (hasChanges && content !== originalContent) {
      fs.writeFileSync(filePath, content, 'utf8')
      fixResults.filesFixed++
      fixResults.fixes.push({
        file: filePath,
        fix: '修复Notification类型不匹配'
      })
      console.log(`✅ 修复 ${path.relative(process.cwd(), filePath)}: Notification类型匹配`)
    }
    
  } catch (error) {
    console.log(`❌ 修复 ${filePath} 失败: ${error.message}`)
  }
}

// 修复文件
function fixFile(filePath) {
  if (filePath.endsWith('.tsx')) {
    fixNotificationCalls(filePath)
  }
}

// 递归修复目录
function fixDirectory(dirPath) {
  try {
    const items = fs.readdirSync(dirPath)
    
    items.forEach(item => {
      const fullPath = path.join(dirPath, item)
      const stat = fs.statSync(fullPath)
      
      if (stat.isDirectory()) {
        // 跳过node_modules和构建输出目录
        if (!item.includes('node_modules') && !item.includes('dist') && 
            !item.includes('build') && !item.includes('.git')) {
          fixDirectory(fullPath)
        }
      } else if (stat.isFile()) {
        // 修复TypeScript/React文件
        if (item.endsWith('.tsx')) {
          fixFile(fullPath)
        }
      }
    })
  } catch (error) {
    console.log(`无法修复目录 ${dirPath}: ${error.message}`)
  }
}

// 主修复函数
function runFixes() {
  console.log('🚀 开始修复所有Notification类型不匹配问题\n')
  
  const srcDir = path.join(__dirname, 'src')
  
  if (!fs.existsSync(srcDir)) {
    console.log('❌ src目录不存在')
    return
  }
  
  console.log('📁 检查文件...\n')
  fixDirectory(srcDir)
  
  // 生成修复报告
  generateFixReport()
}

// 生成修复报告
function generateFixReport() {
  console.log('\n' + '='.repeat(60))
  console.log('📋 Notification类型修复报告')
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
    console.log(`\n🎉 未发现需要修复的Notification类型问题`)
  }
  
  console.log(`\n🔍 推荐的下一步验证:`)
  console.log(`   1. 运行TypeScript类型检查: npx tsc --noEmit`)
  console.log(`   2. 运行ESLint代码质量检查: npx eslint src/`)
  console.log(`   3. 运行构建测试: npm run build`)
}

// 运行修复
runFixes()