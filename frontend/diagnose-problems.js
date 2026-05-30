#!/usr/bin/env node

/**
 * 前端项目问题诊断脚本
 * 检查所有 TypeScript/React 文件的问题
 */

const fs = require('fs')
const path = require('path')

console.log('🔍 开始前端项目问题诊断...\n')

// 检查结果统计
let checkResults = {
  totalFiles: 0,
  filesWithProblems: 0,
  problems: []
}

// 检查文件是否存在语法错误
function checkFileSyntax(filePath) {
  try {
    const content = fs.readFileSync(filePath, 'utf8')
    
    // 检查基本的语法问题
    const problems = []
    
    // 检查未闭合的括号
    const openBraces = (content.match(/\{/g) || []).length
    const closeBraces = (content.match(/\}/g) || []).length
    if (openBraces !== closeBraces) {
      problems.push(`括号不匹配: {${openBraces} vs }${closeBraces}`)
    }
    
    // 检查未闭合的括号
    const openParens = (content.match(/\(/g) || []).length
    const closeParens = (content.match(/\)/g) || []).length
    if (openParens !== closeParens) {
      problems.push(`括号不匹配: (${openParens} vs )${closeParens}`)
    }
    
    // 检查导入问题
    const importLines = content.match(/import.*from/g) || []
    const invalidImports = importLines.filter(line => 
      !line.includes('from') || line.includes('from from')
    )
    if (invalidImports.length > 0) {
      problems.push(`导入语句格式错误: ${invalidImports.length} 处`)
    }
    
    // 检查未使用的导入
    const allImports = content.match(/import\s+[^;]+from\s+['"][^'"]+['"]/g) || []
    const usedImports = []
    
    allImports.forEach(importLine => {
      const importMatch = importLine.match(/import\s+([^;]+)from/)
      if (importMatch) {
        const imports = importMatch[1].replace(/\{([^}]+)\}/g, '$1').split(',')
        imports.forEach(imp => {
          const cleanImp = imp.trim().replace(/as\s+\w+$/, '')
          if (cleanImp && !['*', 'type', 'React'].includes(cleanImp)) {
            const variableName = cleanImp.replace(/^\w+\s+/, '')
            if (variableName && !content.includes(variableName + ' ') && 
                !content.includes('.' + variableName) && 
                !content.includes(variableName + '(')) {
              problems.push(`可能未使用的导入: ${variableName}`)
            }
          }
        })
      }
    })
    
    // 检查React组件定义
    if (filePath.includes('.tsx')) {
      const hasReactImport = content.includes('import React') || content.includes('from \'react\'')
      const hasComponent = content.includes('const') && content.includes('= () =>') || 
                          content.includes('function') || content.includes('React.FC')
      
      if (hasComponent && !hasReactImport) {
        problems.push('React组件缺少React导入')
      }
    }
    
    return problems
  } catch (error) {
    return [`文件读取错误: ${error.message}`]
  }
}

// 检查TypeScript类型问题
function checkTypeScriptTypes(filePath, content) {
  const problems = []
  
  // 检查any类型使用
  const anyCount = (content.match(/\bany\b/g) || []).length
  if (anyCount > 5) {
    problems.push(`过多any类型使用: ${anyCount} 处`)
  }
  
  // 检查未定义的类型
  const typeReferences = content.match(/\b(interface|type)\s+(\w+)/g) || []
  const definedTypes = typeReferences.map(ref => ref.split(' ')[1])
  
  const usedTypes = content.match(/\b(\w+)(?=\s*[;:={])/g) || []
  const undefinedTypes = usedTypes.filter(type => 
    !definedTypes.includes(type) && 
    !['string', 'number', 'boolean', 'any', 'void', 'null', 'undefined', 
      'Date', 'Array', 'Promise', 'Function', 'Object'].includes(type) &&
    type.length > 2 && /^[A-Z]/.test(type)
  )
  
  if (undefinedTypes.length > 0) {
    problems.push(`可能未定义的类型: ${undefinedTypes.slice(0, 5).join(', ')}`)
  }
  
  return problems
}

// 检查文件
function checkFile(filePath) {
  checkResults.totalFiles++
  
  try {
    const content = fs.readFileSync(filePath, 'utf8')
    const problems = []
    
    // 基本语法检查
    problems.push(...checkFileSyntax(filePath))
    
    // TypeScript类型检查
    if (filePath.endsWith('.ts') || filePath.endsWith('.tsx')) {
      problems.push(...checkTypeScriptTypes(filePath, content))
    }
    
    if (problems.length > 0) {
      checkResults.filesWithProblems++
      checkResults.problems.push({
        file: filePath,
        problems: problems
      })
      
      console.log(`❌ ${path.relative(process.cwd(), filePath)}`)
      problems.forEach(problem => {
        console.log(`   ⚠️  ${problem}`)
      })
    } else {
      console.log(`✅ ${path.relative(process.cwd(), filePath)}`)
    }
    
  } catch (error) {
    console.log(`💥 ${path.relative(process.cwd(), filePath)}: ${error.message}`)
    checkResults.filesWithProblems++
  }
}

// 递归检查目录
function checkDirectory(dirPath) {
  try {
    const items = fs.readdirSync(dirPath)
    
    items.forEach(item => {
      const fullPath = path.join(dirPath, item)
      const stat = fs.statSync(fullPath)
      
      if (stat.isDirectory()) {
        // 跳过node_modules和构建输出目录
        if (!item.includes('node_modules') && !item.includes('dist') && 
            !item.includes('build') && !item.includes('.git')) {
          checkDirectory(fullPath)
        }
      } else if (stat.isFile()) {
        // 检查TypeScript/React文件
        if (item.endsWith('.ts') || item.endsWith('.tsx') || 
            item.endsWith('.js') || item.endsWith('.jsx')) {
          checkFile(fullPath)
        }
      }
    })
  } catch (error) {
    console.log(`无法检查目录 ${dirPath}: ${error.message}`)
  }
}

// 主诊断函数
function runDiagnosis() {
  console.log('🚀 前端项目问题诊断开始\n')
  
  const srcDir = path.join(__dirname, 'src')
  
  if (!fs.existsSync(srcDir)) {
    console.log('❌ src目录不存在')
    return
  }
  
  console.log('📁 检查文件...\n')
  checkDirectory(srcDir)
  
  // 生成诊断报告
  generateDiagnosisReport()
}

// 生成诊断报告
function generateDiagnosisReport() {
  console.log('\n' + '='.repeat(60))
  console.log('📋 前端项目问题诊断报告')
  console.log('='.repeat(60))
  
  console.log(`\n📊 检查统计:`)
  console.log(`   总文件数: ${checkResults.totalFiles}`)
  console.log(`   有问题文件: ${checkResults.filesWithProblems}`)
  console.log(`   问题文件比例: ${Math.round((checkResults.filesWithProblems / checkResults.totalFiles) * 100)}%`)
  
  if (checkResults.problems.length > 0) {
    console.log(`\n🔍 详细问题列表:`)
    checkResults.problems.forEach((fileResult, index) => {
      console.log(`\n${index + 1}. ${path.relative(process.cwd(), fileResult.file)}`)
      fileResult.problems.forEach((problem, pIndex) => {
        console.log(`   ${pIndex + 1}) ${problem}`)
      })
    })
    
    console.log(`\n💡 修复建议:`)
    console.log(`   1. 检查并修复语法错误`)
    console.log(`   2. 完善TypeScript类型定义`)
    console.log(`   3. 移除未使用的导入`)
    console.log(`   4. 运行TypeScript编译器检查: npx tsc --noEmit`)
    console.log(`   5. 使用ESLint进行代码质量检查: npx eslint src/`)
  } else {
    console.log(`\n🎉 恭喜！未发现明显问题。`)
  }
  
  console.log(`\n🔧 推荐的下一步操作:`)
  console.log(`   1. 运行TypeScript类型检查`)
  console.log(`   2. 运行ESLint代码质量检查`)
  console.log(`   3. 运行构建测试`)
  console.log(`   4. 启动开发服务器验证功能`)
}

// 运行诊断
runDiagnosis()