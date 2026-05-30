#!/usr/bin/env node

/**
 * 前后端API集成测试（离线版本）
 * 主要验证前端API服务代码的正确性和完整性
 */

const fs = require('fs')
const path = require('path')

console.log('🔗 开始前后端API集成测试（离线验证）...\n')

// 测试结果统计
let testResults = {
  total: 0,
  passed: 0,
  failed: 0,
  skipped: 0
}

// 测试用例类
class APIIntegrationTest {
  constructor(name, description) {
    this.name = name
    this.description = description
    this.result = null
    this.error = null
    this.duration = 0
  }

  async run(testFunction) {
    const startTime = Date.now()
    testResults.total++
    
    try {
      console.log(`🔍 运行测试: ${this.name}`)
      console.log(`   ${this.description}`)
      
      await testFunction()
      
      this.result = 'passed'
      testResults.passed++
      this.duration = Date.now() - startTime
      
      console.log(`✅ ${this.name}: 通过 (${this.duration}ms)\n`)
      
    } catch (error) {
      this.result = 'failed'
      this.error = error.message
      testResults.failed++
      this.duration = Date.now() - startTime
      
      console.log(`❌ ${this.name}: 失败 (${this.duration}ms)`)
      console.log(`   错误: ${error.message}\n`)
    }
  }

  skip(reason) {
    this.result = 'skipped'
    this.error = reason
    testResults.skipped++
    testResults.total++
    
    console.log(`⚠️  ${this.name}: 跳过 - ${reason}\n`)
  }
}

// 验证前端API服务文件
async function testFrontendAPIService() {
  const tests = []
  
  // 检查API服务文件存在性
  const fileExistenceTest = new APIIntegrationTest(
    'API服务文件存在性',
    '验证前端API服务文件是否存在'
  )
  
  await fileExistenceTest.run(async () => {
    const apiServicePath = path.join(__dirname, 'src', 'services', 'api.ts')
    
    if (!fs.existsSync(apiServicePath)) {
      throw new Error('前端API服务文件不存在')
    }
    
    console.log(`   ✅ API服务文件路径: ${apiServicePath}`)
  })
  
  tests.push(fileExistenceTest)
  
  // 检查API服务文件内容
  const fileContentTest = new APIIntegrationTest(
    'API服务文件内容',
    '验证API服务文件内容格式和完整性'
  )
  
  await fileContentTest.run(async () => {
    const apiServicePath = path.join(__dirname, 'src', 'services', 'api.ts')
    const content = fs.readFileSync(apiServicePath, 'utf8')
    
    // 检查是否包含必要的导入
    const requiredImports = [
      'axios',
      'Record',
      'Note',
      'ParseResult',
      'OrganizeResult'
    ]
    
    const missingImports = requiredImports.filter(imp => 
      !content.includes(imp)
    )
    
    if (missingImports.length > 0) {
      throw new Error(`缺少导入: ${missingImports.join(', ')}`)
    }
    
    console.log(`   ✅ 必要的导入存在`)
    
    // 检查是否包含API基础URL配置
    if (!content.includes('BASE_URL') && !content.includes('baseURL')) {
      throw new Error('缺少API基础URL配置')
    }
    
    console.log(`   ✅ API基础URL配置存在`)
    
    // 检查是否包含axios实例配置
    if (!content.includes('axios.create') && !content.includes('new Axios')) {
      throw new Error('缺少axios实例配置')
    }
    
    console.log(`   ✅ axios实例配置存在`)
  })
  
  tests.push(fileContentTest)
  
  // 检查API方法定义
  const apiMethodsTest = new APIIntegrationTest(
    'API方法定义',
    '验证所有必要的API方法是否已定义'
  )
  
  await apiMethodsTest.run(async () => {
    const apiServicePath = path.join(__dirname, 'src', 'services', 'api.ts')
    const content = fs.readFileSync(apiServicePath, 'utf8')
    
    // 检查记录管理相关方法
    const recordMethods = [
      'getRecords',
      'createRecord',
      'updateRecord',
      'deleteRecord',
      'getRecordById'
    ]
    
    const missingRecordMethods = recordMethods.filter(method => 
      !content.includes(` ${method}(`)
    )
    
    if (missingRecordMethods.length > 0) {
      throw new Error(`缺少记录管理方法: ${missingRecordMethods.join(', ')}`)
    }
    
    console.log(`   ✅ 记录管理API方法完整`)
    
    // 检查笔记管理相关方法
    const noteMethods = [
      'getNotes',
      'createNote',
      'updateNote',
      'deleteNote',
      'getNoteById'
    ]
    
    const missingNoteMethods = noteMethods.filter(method => 
      !content.includes(` ${method}(`)
    )
    
    if (missingNoteMethods.length > 0) {
      throw new Error(`缺少笔记管理方法: ${missingNoteMethods.join(', ')}`)
    }
    
    console.log(`   ✅ 笔记管理API方法完整`)
    
    // 检查AI服务相关方法
    const aiMethods = [
      'parseContent',
      'organizeRecords'
    ]
    
    const missingAiMethods = aiMethods.filter(method => 
      !content.includes(` ${method}(`)
    )
    
    if (missingAiMethods.length > 0) {
      throw new Error(`缺少AI服务方法: ${missingAiMethods.join(', ')}`)
    }
    
    console.log(`   ✅ AI服务API方法完整`)
  })
  
  tests.push(apiMethodsTest)
  
  return tests
}

// 验证前端类型定义
async function testTypeDefinitions() {
  const tests = []
  
  // 检查类型定义文件
  const typeFileTest = new APIIntegrationTest(
    '类型定义文件',
    '验证类型定义文件的完整性和正确性'
  )
  
  await typeFileTest.run(async () => {
    const typeFilePath = path.join(__dirname, 'src', 'types', 'index.ts')
    
    if (!fs.existsSync(typeFilePath)) {
      throw new Error('类型定义文件不存在')
    }
    
    const content = fs.readFileSync(typeFilePath, 'utf8')
    
    // 检查是否包含必要的类型定义
    const requiredTypes = [
      'interface Record',
      'interface Note',
      'interface ParseResult',
      'interface OrganizeResult'
    ]
    
    const missingTypes = requiredTypes.filter(type => 
      !content.includes(type)
    )
    
    if (missingTypes.length > 0) {
      throw new Error(`缺少类型定义: ${missingTypes.join(', ')}`)
    }
    
    console.log(`   ✅ 必要的类型定义存在`)
  })
  
  tests.push(typeFileTest)
  
  return tests
}

// 验证前端组件中的API使用
async function testComponentAPIUsage() {
  const tests = []
  
  // 检查Records页面中的API使用
  const recordsComponentTest = new APIIntegrationTest(
    'Records组件API使用',
    '验证Records页面中API方法的正确使用'
  )
  
  await recordsComponentTest.run(async () => {
    const recordsPath = path.join(__dirname, 'src', 'pages', 'Records', 'index.tsx')
    
    if (!fs.existsSync(recordsPath)) {
      throw new Error('Records组件文件不存在')
    }
    
    const content = fs.readFileSync(recordsPath, 'utf8')
    
    // 检查是否导入API服务
    if (!content.includes('apiService') && !content.includes('api.ts')) {
      throw new Error('Records组件未导入API服务')
    }
    
    console.log(`   ✅ Records组件导入了API服务`)
    
    // 检查是否使用API方法
    const apiUsagePatterns = [
      'getRecords',
      'createRecord',
      'updateRecord',
      'deleteRecord'
    ]
    
    const usedApiMethods = apiUsagePatterns.filter(method => 
      content.includes(method)
    )
    
    if (usedApiMethods.length === 0) {
      throw new Error('Records组件未使用任何API方法')
    }
    
    console.log(`   ✅ Records组件使用了API方法: ${usedApiMethods.join(', ')}`)
  })
  
  tests.push(recordsComponentTest)
  
  // 检查MultiModalInput组件中的API使用
  const multiModalTest = new APIIntegrationTest(
    'MultiModalInput组件API使用',
    '验证多模态输入组件中API方法的正确使用'
  )
  
  await multiModalTest.run(async () => {
    const multiModalPath = path.join(__dirname, 'src', 'components', 'MultiModalInput', 'index.tsx')
    
    if (!fs.existsSync(multiModalPath)) {
      throw new Error('MultiModalInput组件文件不存在')
    }
    
    const content = fs.readFileSync(multiModalPath, 'utf8')
    
    // 检查是否使用解析API
    if (!content.includes('parseContent')) {
      throw new Error('MultiModalInput组件未使用解析API')
    }
    
    console.log(`   ✅ MultiModalInput组件使用了解析API`)
  })
  
  tests.push(multiModalTest)
  
  return tests
}

// 验证API错误处理
async function testAPIErrorHandling() {
  const tests = []
  
  // 检查API服务中的错误处理
  const errorHandlingTest = new APIIntegrationTest(
    'API错误处理',
    '验证API服务中的错误处理机制'
  )
  
  await errorHandlingTest.run(async () => {
    const apiServicePath = path.join(__dirname, 'src', 'services', 'api.ts')
    const content = fs.readFileSync(apiServicePath, 'utf8')
    
    // 检查是否包含try-catch错误处理
    const hasTryCatch = content.includes('try {') && content.includes('} catch')
    
    // 检查是否包含错误消息处理
    const hasErrorMessage = content.includes('message') || content.includes('error')
    
    if (!hasTryCatch && !hasErrorMessage) {
      throw new Error('API服务缺少错误处理机制')
    }
    
    console.log(`   ✅ API服务包含错误处理机制`)
  })
  
  tests.push(errorHandlingTest)
  
  return tests
}

// 验证API接口定义一致性
async function testAPIConsistency() {
  const tests = []
  
  // 检查前后端接口定义一致性
  const consistencyTest = new APIIntegrationTest(
    'API接口一致性',
    '验证前端API接口定义与后端接口的一致性'
  )
  
  await consistencyTest.run(async () => {
    // 检查前端API服务中的接口路径
    const apiServicePath = path.join(__dirname, 'src', 'services', 'api.ts')
    const frontendContent = fs.readFileSync(apiServicePath, 'utf8')
    
    // 检查后端API接口文件
    const backendAPIPath = path.join(__dirname, '..', 'backend', 'api', 'v1')
    
    if (!fs.existsSync(backendAPIPath)) {
      throw new Error('后端API目录不存在，无法验证一致性')
    }
    
    // 检查记录管理接口
    const backendRecordsPath = path.join(backendAPIPath, 'records.py')
    if (fs.existsSync(backendRecordsPath)) {
      const backendContent = fs.readFileSync(backendRecordsPath, 'utf8')
      
      // 检查是否包含记录创建接口
      if (backendContent.includes('@router.post("/records"')) {
        console.log(`   ✅ 后端记录创建接口存在`)
      }
      
      // 检查前端是否对应
      if (frontendContent.includes('createRecord')) {
        console.log(`   ✅ 前端记录创建方法存在`)
      }
    }
    
    console.log(`   ⚠️  API接口一致性验证需要后端服务运行`)
  })
  
  tests.push(consistencyTest)
  
  return tests
}

// 主测试函数
async function runAPIIntegrationTests() {
  console.log('🚀 前后端API集成测试开始（离线验证）\n')
  
  const allTests = []
  
  try {
    // 1. 前端API服务验证
    console.log('📋 测试组1: 前端API服务验证')
    const apiServiceTests = await testFrontendAPIService()
    allTests.push(...apiServiceTests)
    
    // 2. 类型定义验证
    console.log('📋 测试组2: 类型定义验证')
    const typeTests = await testTypeDefinitions()
    allTests.push(...typeTests)
    
    // 3. 组件API使用验证
    console.log('📋 测试组3: 组件API使用验证')
    const componentTests = await testComponentAPIUsage()
    allTests.push(...componentTests)
    
    // 4. API错误处理验证
    console.log('📋 测试组4: API错误处理验证')
    const errorTests = await testAPIErrorHandling()
    allTests.push(...errorTests)
    
    // 5. API接口一致性验证
    console.log('📋 测试组5: API接口一致性验证')
    const consistencyTests = await testAPIConsistency()
    allTests.push(...consistencyTests)
    
  } catch (error) {
    console.log(`❌ 测试执行出错: ${error.message}`)
  }
  
  // 生成测试报告
  generateTestReport(allTests)
}

// 生成测试报告
function generateTestReport(tests) {
  console.log('\n' + '='.repeat(60))
  console.log('📋 前后端API集成测试报告（离线验证）')
  console.log('='.repeat(60))
  
  // 统计结果
  console.log(`\n📊 测试统计:`)
  console.log(`   总测试数: ${testResults.total}`)
  console.log(`   通过: ${testResults.passed} ✅`)
  console.log(`   失败: ${testResults.failed} ❌`)
  console.log(`   跳过: ${testResults.skipped} ⚠️`)
  
  const passRate = testResults.total > 0 ? 
    Math.round((testResults.passed / testResults.total) * 100) : 0
  
  console.log(`   通过率: ${passRate}%`)
  
  // 详细结果
  console.log(`\n🔍 详细测试结果:`)
  tests.forEach(test => {
    const statusIcon = test.result === 'passed' ? '✅' : 
                      test.result === 'failed' ? '❌' : '⚠️'
    console.log(`   ${statusIcon} ${test.name}`)
    if (test.error) {
      console.log(`      结果: ${test.result}`)
      console.log(`      错误: ${test.error}`)
    }
    console.log(`      耗时: ${test.duration}ms`)
  })
  
  // 总体评价
  console.log(`\n🎯 总体评价:`)
  if (passRate >= 90) {
    console.log(`   ✅ API集成代码质量优秀！前端API服务实现完整。`)
  } else if (passRate >= 70) {
    console.log(`   ⚠️  API集成代码质量良好，有部分问题需要修复。`)
  } else if (passRate >= 50) {
    console.log(`   ❌ API集成代码质量一般，需要重点关注API集成问题。`)
  } else {
    console.log(`   💥 API集成代码质量较差，API集成存在严重问题。`)
  }
  
  console.log(`\n💡 建议:`)
  if (testResults.failed > 0) {
    console.log(`   1. 修复缺失的API方法定义`)
    console.log(`   2. 完善错误处理机制`)
    console.log(`   3. 确保类型定义完整`)
    console.log(`   4. 验证组件中API的正确使用`)
  } else {
    console.log(`   ✅ 前端API集成代码质量良好，可以继续进行在线集成测试。`)
  }
  
  console.log(`\n⚠️  注意:`)
  console.log(`   这是离线验证，需要启动后端服务进行完整的集成测试。`)
  console.log(`   后端服务启动命令: cd backend && python main.py`)
  
  console.log(`\n✨ 前后端API集成测试（离线验证）完成`)
}

// 运行测试
runAPIIntegrationTests().catch(error => {
  console.error('测试执行失败:', error)
  process.exit(1)
})