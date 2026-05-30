#!/usr/bin/env node

/**
 * 修复前端组件中的解构导入问题
 * 检查并修复所有未使用的解构成员
 */

const fs = require('fs')
const path = require('path')

console.log('🔧 开始修复解构导入问题...\n')

// 修复记录
let fixResults = {
  filesFixed: 0,
  totalFixes: 0,
  fixes: []
}

// 检查文件中的解构问题
function checkDestructuringIssues(filePath) {
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let originalContent = content
    
    // 检查未使用的解构成员
    const destructuringPatterns = [
      // 匹配 const { xxx } = yyy 模式
      /const\s+\{([^}]+)\}\s*=\s*(\w+)/g,
      // 匹配 import { xxx } from 'yyy' 模式
      /import\s+\{([^}]+)\}\s+from\s+['"]([^'"]+)['"]/g
    ]
    
    let hasChanges = false
    
    destructuringPatterns.forEach(pattern => {
      let match
      while ((match = pattern.exec(content)) !== null) {
        const variables = match[1].split(',').map(v => v.trim()).filter(v => v)
        const source = match[2]
        
        // 检查每个变量是否在代码中使用
        const unusedVariables = variables.filter(variable => {
          // 排除React、TypeScript等特殊变量
          if (['React', 'FC', 'Component', 'Props', 'State'].includes(variable)) {
            return false
          }
          
          // 检查变量是否在代码中使用
          const variableRegex = new RegExp(`\\b${variable}\\b`)
          const usageCount = (content.match(variableRegex) || []).length
          
          // 如果变量只出现在定义的地方，说明未使用
          return usageCount <= 1
        })
        
        if (unusedVariables.length > 0) {
          console.log(`   ⚠️  发现未使用的解构成员: ${unusedVariables.join(', ')}`)
          
          // 移除未使用的变量
          const usedVariables = variables.filter(v => !unusedVariables.includes(v))
          
          if (usedVariables.length > 0) {
            // 保留使用的变量
            const replacement = usedVariables.join(', ')
            content = content.replace(match[0], match[0].replace(match[1], replacement))
          } else {
            // 如果没有使用的变量，移除整个解构语句
            content = content.replace(match[0] + '\n', '')
          }
          
          hasChanges = true
          fixResults.totalFixes++
        }
      }
    })
    
    if (hasChanges && content !== originalContent) {
      fs.writeFileSync(filePath, content, 'utf8')
      fixResults.filesFixed++
      fixResults.fixes.push({
        file: filePath,
        fix: '移除未使用的解构成员'
      })
      console.log(`✅ 修复 ${path.relative(process.cwd(), filePath)}`)
    }
    
  } catch (error) {
    console.log(`❌ 检查 ${filePath} 失败: ${error.message}`)
  }
}

// 修复文件
function fixFile(filePath) {
  if (filePath.endsWith('.tsx')) {
    checkDestructuringIssues(filePath)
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
  console.log('🚀 开始修复解构导入问题\n')
  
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
  console.log('📋 解构导入问题修复报告')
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
    console.log(`\n🎉 未发现需要修复的解构导入问题`)
  }
  
  console.log(`\n🔍 推荐的下一步验证:`)
  console.log(`   1. 运行TypeScript类型检查: npx tsc --noEmit`)
  console.log(`   2. 运行ESLint代码质量检查: npx eslint src/`)
  console.log(`   3. 运行构建测试: npm run build`)
}

// 运行修复
runFixes()