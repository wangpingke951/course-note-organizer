#!/usr/bin/env node

/**
 * 前端基础功能测试脚本
 * 用于验证前端代码的基本结构和功能
 */

const fs = require('fs')
const path = require('path')

console.log('🔍 开始前端基础功能测试...\n')

// 检查文件是否存在
function checkFileExists(filePath, description) {
  const exists = fs.existsSync(filePath)
  console.log(`${exists ? '✅' : '❌'} ${description}: ${exists ? '存在' : '缺失'}`)
  return exists
}

// 检查文件内容
function checkFileContent(filePath, requiredContent, description) {
  if (!fs.existsSync(filePath)) {
    console.log(`❌ ${description}: 文件不存在`)
    return false
  }
  
  const content = fs.readFileSync(filePath, 'utf8')
  const hasContent = content.includes(requiredContent)
  console.log(`${hasContent ? '✅' : '❌'} ${description}: ${hasContent ? '包含' : '不包含'}必要内容`)
  return hasContent
}

// 检查目录结构
function checkDirectoryStructure() {
  console.log('\n📁 检查目录结构...')
  
  const requiredDirs = [
    'src',
    'src/components',
    'src/pages', 
    'src/services',
    'src/stores',
    'src/types',
    'src/utils',
    'public'
  ]
  
  let allDirsExist = true
  requiredDirs.forEach(dir => {
    const exists = fs.existsSync(dir)
    console.log(`${exists ? '✅' : '❌'} 目录 ${dir}: ${exists ? '存在' : '缺失'}`)
    if (!exists) allDirsExist = false
  })
  
  return allDirsExist
}

// 检查核心文件
function checkCoreFiles() {
  console.log('\n📄 检查核心文件...')
  
  const coreFiles = [
    { path: 'package.json', desc: '项目配置文件' },
    { path: 'vite.config.ts', desc: '构建配置文件' },
    { path: 'tsconfig.json', desc: 'TypeScript配置' },
    { path: 'tailwind.config.js', desc: '样式配置' },
    { path: 'index.html', desc: 'HTML入口文件' },
    { path: 'src/App.tsx', desc: '应用主组件' },
    { path: 'src/main.tsx', desc: '应用入口' },
    { path: 'src/index.css', desc: '全局样式' },
    { path: 'public/electron.js', desc: 'Electron主进程' },
    { path: 'public/preload.js', desc: 'Electron预加载脚本' }
  ]
  
  let allFilesExist = true
  coreFiles.forEach(file => {
    if (!checkFileExists(file.path, file.desc)) {
      allFilesExist = false
    }
  })
  
  return allFilesExist
}

// 检查页面组件
function checkPageComponents() {
  console.log('\n📱 检查页面组件...')
  
  const pages = [
    'Home',
    'Records', 
    'Notes',
    'AIOrganize',
    'Settings'
  ]
  
  let allPagesExist = true
  pages.forEach(page => {
    const pageDir = `src/pages/${page}`
    const indexPath = `${pageDir}/index.tsx`
    
    const dirExists = fs.existsSync(pageDir)
    const fileExists = fs.existsSync(indexPath)
    
    console.log(`${dirExists && fileExists ? '✅' : '❌'} 页面 ${page}: ${dirExists && fileExists ? '完整' : '不完整'}`)
    
    if (!dirExists || !fileExists) {
      allPagesExist = false
    }
  })
  
  return allPagesExist
}

// 检查组件
function checkComponents() {
  console.log('\n🔧 检查组件...')
  
  const components = [
    { name: 'Layout', required: true },
    { name: 'MultiModalInput', required: true },
    { name: 'QuickAction', required: true }
  ]
  
  let allComponentsExist = true
  components.forEach(comp => {
    const compDir = `src/components/${comp.name}`
    const indexPath = `${compDir}/index.tsx`
    
    const dirExists = fs.existsSync(compDir)
    const fileExists = fs.existsSync(indexPath)
    
    const status = dirExists && fileExists
    console.log(`${status ? '✅' : comp.required ? '❌' : '⚠️'} 组件 ${comp.name}: ${status ? '完整' : comp.required ? '缺失' : '可选'}`)
    
    if (comp.required && !status) {
      allComponentsExist = false
    }
  })
  
  return allComponentsExist
}

// 检查TypeScript类型
function checkTypeScriptTypes() {
  console.log('\n📊 检查TypeScript类型...')
  
  const typeFiles = [
    'src/types/index.ts'
  ]
  
  let allTypesExist = true
  typeFiles.forEach(file => {
    if (!checkFileExists(file, '类型定义文件')) {
      allTypesExist = false
    }
  })
  
  return allTypesExist
}

// 主测试函数
function runTests() {
  console.log('🚀 前端基础功能测试开始\n')
  
  const results = {
    directoryStructure: checkDirectoryStructure(),
    coreFiles: checkCoreFiles(),
    pageComponents: checkPageComponents(),
    components: checkComponents(),
    typescriptTypes: checkTypeScriptTypes()
  }
  
  console.log('\n' + '='.repeat(50))
  console.log('📋 测试结果汇总')
  console.log('='.repeat(50))
  
  const totalTests = Object.keys(results).length
  const passedTests = Object.values(results).filter(Boolean).length
  
  Object.entries(results).forEach(([test, passed]) => {
    console.log(`${passed ? '✅' : '❌'} ${test}: ${passed ? '通过' : '失败'}`)
  })
  
  console.log('\n' + '='.repeat(50))
  console.log(`🎯 总体结果: ${passedTests}/${totalTests} 项测试通过`)
  
  if (passedTests === totalTests) {
    console.log('✅ 所有基础测试通过！前端代码结构完整。')
    console.log('\n💡 建议下一步:')
    console.log('1. 运行 TypeScript 类型检查')
    console.log('2. 进行代码质量检查')
    console.log('3. 测试构建过程')
    console.log('4. 运行功能测试')
  } else {
    console.log('❌ 部分测试失败，请检查缺失的文件和组件。')
    process.exit(1)
  }
  
  console.log('\n✨ 前端基础功能测试完成')
}

// 运行测试
runTests()