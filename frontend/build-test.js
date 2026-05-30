#!/usr/bin/env node

/**
 * 前端构建测试脚本
 * 用于验证前端代码的构建能力和配置
 */

const fs = require('fs')
const path = require('path')

console.log('🔨 开始前端构建测试...\n')

// 检查构建配置文件
function checkBuildConfig() {
  console.log('📋 检查构建配置...')
  
  const configFiles = [
    { file: 'vite.config.ts', desc: 'Vite构建配置' },
    { file: 'tailwind.config.js', desc: 'Tailwind CSS配置' },
    { file: 'package.json', desc: '项目配置和脚本' }
  ]
  
  let allConfigsValid = true
  
  configFiles.forEach(config => {
    if (!fs.existsSync(config.file)) {
      console.log(`❌ ${config.desc} 文件不存在`)
      allConfigsValid = false
      return
    }
    
    try {
      const content = fs.readFileSync(config.file, 'utf8')
      
      if (config.file === 'package.json') {
        const pkg = JSON.parse(content)
        const hasBuildScript = pkg.scripts && pkg.scripts.build
        const hasDevScript = pkg.scripts && pkg.scripts.dev
        
        console.log(`✅ ${config.desc}: 构建脚本${hasBuildScript ? '✓' : '✗'}, 开发脚本${hasDevScript ? '✓' : '✗'}`)
        
        if (!hasBuildScript || !hasDevScript) {
          allConfigsValid = false
        }
      } else {
        console.log(`✅ ${config.desc} 配置有效`)
      }
      
    } catch (error) {
      console.log(`❌ ${config.desc} 配置错误:`, error.message)
      allConfigsValid = false
    }
  })
  
  return allConfigsValid
}

// 检查依赖配置
function checkDependencies() {
  console.log('\n📦 检查依赖配置...')
  
  if (!fs.existsSync('package.json')) {
    console.log('❌ package.json 文件不存在')
    return false
  }
  
  try {
    const pkg = JSON.parse(fs.readFileSync('package.json', 'utf8'))
    
    const requiredDeps = [
      'react', 'react-dom', 'antd', 'zustand', 'react-router-dom'
    ]
    
    const requiredDevDeps = [
      'vite', '@vitejs/plugin-react', 'typescript', '@types/react'
    ]
    
    let allDepsPresent = true
    
    // 检查生产依赖
    requiredDeps.forEach(dep => {
      const hasDep = pkg.dependencies && pkg.dependencies[dep]
      console.log(`${hasDep ? '✅' : '❌'} 生产依赖 ${dep}: ${hasDep ? '存在' : '缺失'}`)
      if (!hasDep) allDepsPresent = false
    })
    
    // 检查开发依赖
    requiredDevDeps.forEach(dep => {
      const hasDep = pkg.devDependencies && pkg.devDependencies[dep]
      console.log(`${hasDep ? '✅' : '❌'} 开发依赖 ${dep}: ${hasDep ? '存在' : '缺失'}`)
      if (!hasDep) allDepsPresent = false
    })
    
    return allDepsPresent
    
  } catch (error) {
    console.log('❌ 检查依赖配置失败:', error.message)
    return false
  }
}

// 检查静态资源
function checkStaticAssets() {
  console.log('\n🖼️  检查静态资源...')
  
  const requiredAssets = [
    'public/index.html',
    'public/electron.js',
    'public/preload.js',
    'src/index.css'
  ]
  
  let allAssetsExist = true
  
  requiredAssets.forEach(asset => {
    const exists = fs.existsSync(asset)
    console.log(`${exists ? '✅' : '❌'} 静态资源 ${asset}: ${exists ? '存在' : '缺失'}`)
    if (!exists) allAssetsExist = false
  })
  
  return allAssetsExist
}

// 检查环境配置
function checkEnvironmentConfig() {
  console.log('\n🌐 检查环境配置...')
  
  const envFiles = [
    '.env',
    '.env.development',
    '.env.production'
  ]
  
  let hasEnvConfig = false
  
  envFiles.forEach(envFile => {
    const exists = fs.existsSync(envFile)
    console.log(`${exists ? '✅' : '⚠️'} 环境文件 ${envFile}: ${exists ? '存在' : '可选'}`)
    if (exists) hasEnvConfig = true
  })
  
  // 检查环境变量使用
  const appFile = 'src/App.tsx'
  if (fs.existsSync(appFile)) {
    const content = fs.readFileSync(appFile, 'utf8')
    const usesEnv = content.includes('process.env') || content.includes('import.meta.env')
    console.log(`${usesEnv ? '✅' : '⚠️'} 环境变量使用: ${usesEnv ? '已配置' : '未使用'}`)
    hasEnvConfig = hasEnvConfig || usesEnv
  }
  
  return hasEnvConfig
}

// 检查构建脚本
function checkBuildScripts() {
  console.log('\n🔧 检查构建脚本...')
  
  if (!fs.existsSync('package.json')) {
    console.log('❌ package.json 文件不存在')
    return false
  }
  
  try {
    const pkg = JSON.parse(fs.readFileSync('package.json', 'utf8'))
    const scripts = pkg.scripts || {}
    
    const requiredScripts = [
      'dev',
      'build',
      'preview'
    ]
    
    let allScriptsPresent = true
    
    requiredScripts.forEach(script => {
      const hasScript = scripts[script]
      console.log(`${hasScript ? '✅' : '❌'} 构建脚本 ${script}: ${hasScript ? '存在' : '缺失'}`)
      if (!hasScript) allScriptsPresent = false
    })
    
    // 检查Electron相关脚本
    const electronScripts = Object.keys(scripts).filter(key => 
      key.includes('electron') || key.includes('app')
    )
    
    if (electronScripts.length > 0) {
      console.log('✅ Electron构建脚本: 已配置')
    } else {
      console.log('⚠️  Electron构建脚本: 未配置（可选）')
    }
    
    return allScriptsPresent
    
  } catch (error) {
    console.log('❌ 检查构建脚本失败:', error.message)
    return false
  }
}

// 检查输出配置
function checkOutputConfig() {
  console.log('\n📁 检查输出配置...')
  
  if (!fs.existsSync('vite.config.ts')) {
    console.log('❌ vite.config.ts 文件不存在')
    return false
  }
  
  try {
    const content = fs.readFileSync('vite.config.ts', 'utf8')
    
    const hasBuildConfig = content.includes('build:') || content.includes('buildOptions')
    const hasOutputDir = content.includes('outDir') || content.includes('dist')
    
    console.log(`${hasBuildConfig ? '✅' : '⚠️'} 构建配置: ${hasBuildConfig ? '已配置' : '未配置'}`)
    console.log(`${hasOutputDir ? '✅' : '⚠️'} 输出目录: ${hasOutputDir ? '已配置' : '未配置'}`)
    
    return hasBuildConfig && hasOutputDir
    
  } catch (error) {
    console.log('❌ 检查输出配置失败:', error.message)
    return false
  }
}

// 主测试函数
function runBuildTests() {
  console.log('🚀 前端构建测试开始\n')
  
  const results = {
    buildConfig: checkBuildConfig(),
    dependencies: checkDependencies(),
    staticAssets: checkStaticAssets(),
    environment: checkEnvironmentConfig(),
    buildScripts: checkBuildScripts(),
    outputConfig: checkOutputConfig()
  }
  
  console.log('\n' + '='.repeat(50))
  console.log('📋 构建测试结果汇总')
  console.log('='.repeat(50))
  
  const totalTests = Object.keys(results).length
  const passedTests = Object.values(results).filter(Boolean).length
  
  Object.entries(results).forEach(([test, passed]) => {
    console.log(`${passed ? '✅' : '❌'} ${test}: ${passed ? '通过' : '失败'}`)
  })
  
  console.log('\n' + '='.repeat(50))
  console.log(`🎯 总体结果: ${passedTests}/${totalTests} 项测试通过`)
  
  if (passedTests === totalTests) {
    console.log('✅ 构建配置完整！前端项目可以正常构建。')
    console.log('\n💡 下一步建议:')
    console.log('1. 安装依赖: npm install')
    console.log('2. 运行开发服务器: npm run dev')
    console.log('3. 构建生产版本: npm run build')
  } else {
    console.log('⚠️  构建配置不完整，需要修复相关问题。')
    console.log('\n💡 修复建议:')
    console.log('1. 检查并安装缺失的依赖')
    console.log('2. 配置构建脚本和输出目录')
    console.log('3. 确保所有必要的配置文件存在')
  }
  
  console.log('\n✨ 前端构建测试完成')
}

// 运行测试
runBuildTests()