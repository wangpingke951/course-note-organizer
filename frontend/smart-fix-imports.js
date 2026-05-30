#!/usr/bin/env node

/**
 * 智能修复前端组件导入问题
 * 检查并修复所有被过度清理的导入语句
 */

const fs = require('fs')
const path = require('path')

console.log('🔧 开始智能修复导入问题...\n')

// 修复记录
let fixResults = {
  filesFixed: 0,
  totalFixes: 0,
  fixes: []
}

// 组件所需的导入映射
const componentImports = {
  'Card': 'antd',
  'Table': 'antd',
  'Button': 'antd',
  'Space': 'antd',
  'Tag': 'antd',
  'Input': 'antd',
  'Select': 'antd',
  'DatePicker': 'antd',
  'Modal': 'antd',
  'Form': 'antd',
  'message': 'antd',
  'Popconfirm': 'antd',
  'Tooltip': 'antd',
  'Typography': 'antd',
  'Dropdown': 'antd',
  'Row': 'antd',
  'Col': 'antd',
  'Divider': 'antd',
  'Alert': 'antd',
  'Switch': 'antd',
  'Progress': 'antd',
  'Tabs': 'antd',
  'Spin': 'antd',
  'Upload': 'antd',
  'PlusOutlined': '@ant-design/icons',
  'SearchOutlined': '@ant-design/icons',
  'EditOutlined': '@ant-design/icons',
  'DeleteOutlined': '@ant-design/icons',
  'EyeOutlined': '@ant-design/icons',
  'FileTextOutlined': '@ant-design/icons',
  'LinkOutlined': '@ant-design/icons',
  'PictureOutlined': '@ant-design/icons',
  'AudioOutlined': '@ant-design/icons',
  'DownOutlined': '@ant-design/icons',
  'SettingOutlined': '@ant-design/icons',
  'CloudOutlined': '@ant-design/icons',
  'ReloadOutlined': '@ant-design/icons',
  'SaveOutlined': '@ant-design/icons',
  'UserOutlined': '@ant-design/icons',
  'ApiOutlined': '@ant-design/icons',
  'SecurityScanOutlined': '@ant-design/icons',
  'RobotOutlined': '@ant-design/icons',
  'PauseCircleOutlined': '@ant-design/icons',
  'React': 'react',
  'useState': 'react',
  'useEffect': 'react',
  'useRef': 'react',
  'FC': 'react',
  'dayjs': 'dayjs',
  'useAppStore': '@/stores/appStore',
  'apiService': '@/services/api',
  'MultiModalInput': '@/components/MultiModalInput',
  'QuickAction': '@/components/QuickAction',
  'useNavigate': 'react-router-dom'
}

// 智能修复文件导入
function smartFixImports(filePath) {
  try {
    let content = fs.readFileSync(filePath, 'utf8')
    let originalContent = content
    
    // 检查文件中使用的组件
    const usedComponents = []
    
    Object.keys(componentImports).forEach(component => {
      // 检查组件是否在代码中使用
      const componentRegex = new RegExp(`\\b${component}\\b`)
      if (content.match(componentRegex)) {
        usedComponents.push(component)
      }
    })
    
    // 检查是否已经有导入语句
    const hasImports = content.includes('import ')
    
    if (!hasImports && usedComponents.length > 0) {
      // 构建导入语句
      const antdImports = usedComponents.filter(c => componentImports[c] === 'antd')
      const iconImports = usedComponents.filter(c => componentImports[c] === '@ant-design/icons')
      const reactImports = usedComponents.filter(c => componentImports[c] === 'react')
      const otherImports = usedComponents.filter(c => !['antd', '@ant-design/icons', 'react'].includes(componentImports[c]))
      
      let importStatements = []
      
      // React导入
      if (reactImports.length > 0) {
        importStatements.push(`import { ${reactImports.join(', ')} } from 'react'`)
      }
      
      // Ant Design导入
      if (antdImports.length > 0) {
        importStatements.push(`import { ${antdImports.join(', ')} } from 'antd'`)
      }
      
      // 图标导入
      if (iconImports.length > 0) {
        importStatements.push(`import { ${iconImports.join(', ')} } from '@ant-design/icons'`)
      }
      
      // 其他导入
      otherImports.forEach(component => {
        const source = componentImports[component]
        importStatements.push(`import { ${component} } from '${source}'`)
      })
      
      // 添加导入语句到文件开头
      const newContent = importStatements.join('\n') + '\n\n' + content
      
      if (newContent !== originalContent) {
        fs.writeFileSync(filePath, newContent, 'utf8')
        fixResults.filesFixed++
        fixResults.totalFixes += importStatements.length
        fixResults.fixes.push({
          file: filePath,
          fix: `添加 ${importStatements.length} 个导入语句`
        })
        console.log(`✅ 修复 ${path.relative(process.cwd(), filePath)}: 添加导入语句`)
      }
    }
    
  } catch (error) {
    console.log(`❌ 修复 ${filePath} 失败: ${error.message}`)
  }
}

// 修复文件
function fixFile(filePath) {
  if (filePath.endsWith('.tsx')) {
    smartFixImports(filePath)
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
  console.log('🚀 开始智能修复导入问题\n')
  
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
  console.log('📋 智能导入修复报告')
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
    console.log(`\n🎉 未发现需要修复的导入问题`)
  }
  
  console.log(`\n🔍 推荐的下一步验证:`)
  console.log(`   1. 运行TypeScript类型检查: npx tsc --noEmit`)
  console.log(`   2. 运行ESLint代码质量检查: npx eslint src/`)
  console.log(`   3. 运行构建测试: npm run build`)
}

// 运行修复
runFixes()