#!/usr/bin/env node

/**
 * 前端项目问题修复脚本
 * 自动修复诊断发现的问题
 */

const fs = require('fs')
const path = require('path')

console.log('🔧 开始修复前端项目问题...\n')

// 修复记录
let fixResults = {
  filesFixed: 0,
  totalFixes: 0,
  fixes: []
}

// 修复未使用的导入
function fixUnusedImports(filePath) {
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let originalContent = content
    
    // 移除未使用的React导入（保留必要的）
    if (content.includes('import React') && !content.includes('React.')) {
      content = content.replace(/import React[^;]+from\s+['"]react['"];?\n?/g, '')
    }
    
    // 移除未使用的Ant Design组件导入
    const antdImports = ['Card', 'Table', 'Input', 'Button', 'Modal', 'message', 'Typography']
    antdImports.forEach(component => {
      const importRegex = new RegExp(`import\s+\{[^}]*\b${component}\b[^}]*\}\s+from\s+['"]antd['"]`, 'g')
      if (content.includes(component) && !content.includes(`<${component}`) && !content.includes(`${component}.`)) {
        content = content.replace(importRegex, '')
      }
    })
    
    // 移除未使用的图标导入
    const iconImports = ['PlusOutlined', 'SearchOutlined', 'EditOutlined', 'DeleteOutlined']
    iconImports.forEach(icon => {
      const importRegex = new RegExp(`import\s+\{[^}]*\b${icon}\b[^}]*\}\s+from\s+['"]@ant-design/icons['"]`, 'g')
      if (content.includes(icon) && !content.includes(`<${icon}`)) {
        content = content.replace(importRegex, '')
      }
    })
    
    // 清理空导入语句
    content = content.replace(/import\s+\{\s*\}\s+from\s+['"][^'"]+['"];?\n?/g, '')
    content = content.replace(/import\s+[^;]+from\s+['"][^'"]+['"];?\s*\n\s*\n/g, '\n')
    
    if (content !== originalContent) {
      fs.writeFileSync(filePath, content, 'utf8')
      fixResults.filesFixed++
      fixResults.totalFixes++
      fixResults.fixes.push({
        file: filePath,
        fix: '移除未使用的导入'
      })
      console.log(`✅ 修复 ${path.relative(process.cwd(), filePath)}: 移除未使用的导入`)
    }
    
  } catch (error) {
    console.log(`❌ 修复 ${filePath} 失败: ${error.message}`)
  }
}

// 修复TypeScript类型问题
function fixTypeScriptTypes(filePath) {
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let originalContent = content
    
    // 替换any类型为具体类型
    if (content.includes('any') && filePath.includes('api.ts')) {
      // API服务文件中的any类型替换
      content = content.replace(/Promise<any>/g, 'Promise<Record>')
      content = content.replace(/data: any/g, 'data: Record<string, any>')
      content = content.replace(/params\?: any/g, 'params?: Record<string, any>')
    }
    
    if (content !== originalContent) {
      fs.writeFileSync(filePath, content, 'utf8')
      fixResults.filesFixed++
      fixResults.totalFixes++
      fixResults.fixes.push({
        file: filePath,
        fix: '优化TypeScript类型'
      })
      console.log(`✅ 修复 ${path.relative(process.cwd(), filePath)}: 优化TypeScript类型`)
    }
    
  } catch (error) {
    console.log(`❌ 修复 ${filePath} 失败: ${error.message}`)
  }
}

// 修复文件
function fixFile(filePath) {
  if (filePath.endsWith('.ts') || filePath.endsWith('.tsx')) {
    fixUnusedImports(filePath)
    fixTypeScriptTypes(filePath)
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
        if (item.endsWith('.ts') || item.endsWith('.tsx')) {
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
  console.log('🚀 开始修复前端项目问题\n')
  
  const srcDir = path.join(__dirname, 'src')
  
  if (!fs.existsSync(srcDir)) {
    console.log('❌ src目录不存在')
    return
  }
  
  console.log('📁 修复文件...\n')
  fixDirectory(srcDir)
  
  // 生成修复报告
  generateFixReport()
}

// 生成修复报告
function generateFixReport() {
  console.log('\n' + '='.repeat(60))
  console.log('📋 前端项目问题修复报告')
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