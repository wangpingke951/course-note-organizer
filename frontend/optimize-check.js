#!/usr/bin/env node

/**
 * 前端性能优化和代码质量检查脚本
 * 用于检查代码质量和性能优化点
 */

const fs = require('fs')
const path = require('path')

console.log('🔍 开始前端性能优化和代码质量检查...\n')

// 检查文件大小
function checkFileSizes() {
  console.log('📊 检查文件大小...')
  
  const filesToCheck = [
    'src/App.tsx',
    'src/pages/Home/index.tsx',
    'src/pages/Records/index.tsx',
    'src/pages/Notes/index.tsx',
    'src/pages/AIOrganize/index.tsx',
    'src/pages/Settings/index.tsx'
  ]
  
  let allFilesOptimal = true
  
  filesToCheck.forEach(file => {
    if (!fs.existsSync(file)) return
    
    const stats = fs.statSync(file)
    const sizeKB = Math.round(stats.size / 1024)
    
    const isOptimal = sizeKB < 50 // 建议文件大小小于50KB
    
    console.log(`${isOptimal ? '✅' : '⚠️'} ${file}: ${sizeKB}KB ${isOptimal ? '(优化)' : '(建议拆分)'}`)
    
    if (!isOptimal) {
      allFilesOptimal = false
    }
  })
  
  return allFilesOptimal
}

// 检查组件复杂度
function checkComponentComplexity() {
  console.log('\n⚛️  检查组件复杂度...')
  
  const componentFiles = [
    'src/pages/Records/index.tsx',
    'src/pages/Notes/index.tsx',
    'src/pages/AIOrganize/index.tsx'
  ]
  
  let allComponentsOptimal = true
  
  componentFiles.forEach(file => {
    if (!fs.existsSync(file)) return
    
    const content = fs.readFileSync(file, 'utf8')
    
    // 估算行数
    const lines = content.split('\n').length
    
    // 估算函数数量
    const functionCount = (content.match(/function\s+\w+|const\s+\w+\s*=/g) || []).length
    
    // 估算状态数量
    const stateCount = (content.match(/useState/g) || []).length
    
    const isComplex = lines > 300 || functionCount > 10 || stateCount > 5
    
    console.log(`${isComplex ? '⚠️' : '✅'} ${file}: ${lines}行, ${functionCount}个函数, ${stateCount}个状态 ${isComplex ? '(建议重构)' : '(良好)'}`)
    
    if (isComplex) {
      allComponentsOptimal = false
    }
  })
  
  return allComponentsOptimal
}

// 检查导入优化
function checkImportOptimization() {
  console.log('\n🔗 检查导入优化...')
  
  const filesToCheck = [
    'src/App.tsx',
    'src/pages/Records/index.tsx'
  ]
  
  let allImportsOptimal = true
  
  filesToCheck.forEach(file => {
    if (!fs.existsSync(file)) return
    
    const content = fs.readFileSync(file, 'utf8')
    
    // 检查是否使用路径别名
    const usesAliases = content.includes('@/') || content.includes('@components/')
    
    // 检查是否使用按需导入
    const usesNamedImports = content.includes('import {') && content.includes('} from')
    
    // 检查是否有未使用的导入
    const importLines = content.match(/import.*from/g) || []
    const totalImports = importLines.length
    
    console.log(`${usesAliases && usesNamedImports ? '✅' : '⚠️'} ${file}: 路径别名${usesAliases ? '✓' : '✗'}, 按需导入${usesNamedImports ? '✓' : '✗'}, ${totalImports}个导入`)
    
    if (!usesAliases || !usesNamedImports) {
      allImportsOptimal = false
    }
  })
  
  return allImportsOptimal
}

// 检查性能优化点
function checkPerformanceOptimizations() {
  console.log('\n⚡ 检查性能优化点...')
  
  const optimizationPoints = [
    {
      name: 'React.memo使用',
      check: () => {
        const files = ['src/pages/Records/index.tsx', 'src/pages/Notes/index.tsx']
        return files.some(file => 
          fs.existsSync(file) && fs.readFileSync(file, 'utf8').includes('React.memo')
        )
      },
      description: '使用React.memo优化组件重渲染'
    },
    {
      name: 'useMemo使用',
      check: () => {
        const files = ['src/pages/Records/index.tsx', 'src/pages/AIOrganize/index.tsx']
        return files.some(file => 
          fs.existsSync(file) && fs.readFileSync(file, 'utf8').includes('useMemo')
        )
      },
      description: '使用useMemo缓存计算结果'
    },
    {
      name: 'useCallback使用',
      check: () => {
        const files = ['src/pages/Records/index.tsx']
        return files.some(file => 
          fs.existsSync(file) && fs.readFileSync(file, 'utf8').includes('useCallback')
        )
      },
      description: '使用useCallback缓存函数引用'
    },
    {
      name: '懒加载使用',
      check: () => {
        const files = ['src/App.tsx']
        return files.some(file => 
          fs.existsSync(file) && fs.readFileSync(file, 'utf8').includes('lazy')
        )
      },
      description: '使用React.lazy进行代码分割'
    }
  ]
  
  let implementedCount = 0
  
  optimizationPoints.forEach(point => {
    const isImplemented = point.check()
    if (isImplemented) implementedCount++
    
    console.log(`${isImplemented ? '✅' : '⚠️'} ${point.name}: ${isImplemented ? '已实现' : '未实现'} - ${point.description}`)
  })
  
  const implementationRate = implementedCount / optimizationPoints.length
  return implementationRate > 0.5
}

// 检查错误处理
function checkErrorHandling() {
  console.log('\n🛡️  检查错误处理...')
  
  const filesToCheck = [
    'src/pages/Records/index.tsx',
    'src/services/api.ts'
  ]
  
  let hasErrorHandling = false
  
  filesToCheck.forEach(file => {
    if (!fs.existsSync(file)) return
    
    const content = fs.readFileSync(file, 'utf8')
    
    const hasTryCatch = content.includes('try {') && content.includes('} catch')
    const hasErrorBoundary = content.includes('ErrorBoundary')
    const hasFallbackUI = content.includes('fallback')
    
    if (hasTryCatch || hasErrorBoundary || hasFallbackUI) {
      hasErrorHandling = true
      console.log(`✅ ${file}: 包含错误处理机制`)
    } else {
      console.log(`⚠️  ${file}: 缺少错误处理机制`)
    }
  })
  
  return hasErrorHandling
}

// 检查可访问性
function checkAccessibility() {
  console.log('\n♿ 检查可访问性...')
  
  const filesToCheck = ['src/pages/Records/index.tsx']
  
  let hasAccessibility = false
  
  filesToCheck.forEach(file => {
    if (!fs.existsSync(file)) return
    
    const content = fs.readFileSync(file, 'utf8')
    
    const hasAltText = content.includes('alt=')
    const hasAriaLabels = content.includes('aria-') || content.includes('role=')
    const hasKeyboardSupport = content.includes('onKeyPress') || content.includes('tabIndex')
    
    if (hasAltText || hasAriaLabels || hasKeyboardSupport) {
      hasAccessibility = true
      console.log(`✅ ${file}: 包含可访问性特性`)
    } else {
      console.log(`⚠️  ${file}: 可访问性特性较少`)
    }
  })
  
  return hasAccessibility
}

// 主检查函数
function runOptimizationChecks() {
  console.log('🚀 前端性能优化和代码质量检查开始\n')
  
  const results = {
    fileSizes: checkFileSizes(),
    componentComplexity: checkComponentComplexity(),
    importOptimization: checkImportOptimization(),
    performanceOptimizations: checkPerformanceOptimizations(),
    errorHandling: checkErrorHandling(),
    accessibility: checkAccessibility()
  }
  
  console.log('\n' + '='.repeat(50))
  console.log('📋 优化检查结果汇总')
  console.log('='.repeat(50))
  
  const totalChecks = Object.keys(results).length
  const passedChecks = Object.values(results).filter(Boolean).length
  
  Object.entries(results).forEach(([check, passed]) => {
    console.log(`${passed ? '✅' : '⚠️'} ${check}: ${passed ? '良好' : '需要改进'}`)
  })
  
  console.log('\n' + '='.repeat(50))
  console.log(`🎯 总体结果: ${passedChecks}/${totalChecks} 项检查良好`)
  
  const score = Math.round((passedChecks / totalChecks) * 100)
  
  if (score >= 80) {
    console.log(`✅ 代码质量优秀 (${score}%)`)
  } else if (score >= 60) {
    console.log(`⚠️  代码质量良好 (${score}%)，有改进空间`)
  } else {
    console.log(`❌ 代码质量需要改进 (${score}%)`)
  }
  
  console.log('\n💡 优化建议:')
  console.log('1. 拆分大型组件，保持单一职责')
  console.log('2. 实现React性能优化（memo、useMemo、useCallback）')
  console.log('3. 添加错误边界和错误处理机制')
  console.log('4. 改进可访问性支持')
  console.log('5. 使用代码分割和懒加载')
  
  console.log('\n✨ 前端性能优化和代码质量检查完成')
}

// 运行检查
runOptimizationChecks()