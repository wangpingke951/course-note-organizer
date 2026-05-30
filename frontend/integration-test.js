#!/usr/bin/env node

/**
 * 前后端集成测试脚本
 * 验证前端与后端API的完整集成
 */

const axios = require('axios')
const fs = require('fs')
const path = require('path')

console.log('🔗 开始前后端集成测试...\n')

// 测试配置
const CONFIG = {
  API_BASE_URL: 'http://localhost:8000/api/v1',
  TEST_TIMEOUT: 10000,
  MAX_RETRIES: 3
}

// 测试数据
const TEST_DATA = {
  record: {
    source_type: 'text',
    content: '这是一个测试记录内容，用于验证前后端集成功能。',
    summary: '测试记录摘要',
    tags: ['测试', '集成'],
    metadata: { test: true }
  },
  note: {
    title: '测试笔记',
    content: '# 测试笔记内容\n\n这是用于集成测试的笔记内容。',
    tags: ['测试', '笔记']
  }
}

// 测试结果统计
let testResults = {
  total: 0,
  passed: 0,
  failed: 0,
  skipped: 0
}

// 测试用例类
class IntegrationTest {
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

// API客户端
class ApiClient {
  constructor(baseURL) {
    this.client = axios.create({
      baseURL,
      timeout: CONFIG.TEST_TIMEOUT,
      headers: {
        'Content-Type': 'application/json'
      }
    })
  }

  async request(method, url, data = null, retryCount = 0) {
    try {
      const response = await this.client({
        method,
        url,
        data
      })
      return response.data
    } catch (error) {
      if (retryCount < CONFIG.MAX_RETRIES && error.code === 'ECONNREFUSED') {
        console.log(`   🔄 重试 ${retryCount + 1}/${CONFIG.MAX_RETRIES}`)
        await new Promise(resolve => setTimeout(resolve, 1000))
        return this.request(method, url, data, retryCount + 1)
      }
      throw error
    }
  }

  async get(url) {
    return this.request('GET', url)
  }

  async post(url, data) {
    return this.request('POST', url, data)
  }

  async put(url, data) {
    return this.request('PUT', url, data)
  }

  async delete(url) {
    return this.request('DELETE', url)
  }
}

// 健康检查测试
async function testHealthCheck() {
  const test = new IntegrationTest(
    '健康检查',
    '验证后端服务是否正常运行'
  )
  
  await test.run(async () => {
    const api = new ApiClient(CONFIG.API_BASE_URL)
    const response = await api.get('/health')
    
    if (!response.success) {
      throw new Error('健康检查失败')
    }
    
    console.log('   ✅ 后端服务正常运行')
  })
  
  return test
}

// 记录管理API测试
async function testRecordsAPI() {
  const tests = []
  
  // 创建记录测试
  const createTest = new IntegrationTest(
    '创建记录',
    '测试记录创建API'
  )
  
  await createTest.run(async () => {
    const api = new ApiClient(CONFIG.API_BASE_URL)
    const response = await api.post('/records', TEST_DATA.record)
    
    if (!response.success || !response.data.id) {
      throw new Error('记录创建失败')
    }
    
    console.log(`   ✅ 记录创建成功，ID: ${response.data.id}`)
    TEST_DATA.record.id = response.data.id // 保存ID用于后续测试
  })
  
  tests.push(createTest)
  
  // 获取记录列表测试
  const listTest = new IntegrationTest(
    '获取记录列表',
    '测试记录列表查询API'
  )
  
  await listTest.run(async () => {
    const api = new ApiClient(CONFIG.API_BASE_URL)
    const response = await api.get('/records')
    
    if (!response.success || !Array.isArray(response.data)) {
      throw new Error('获取记录列表失败')
    }
    
    console.log(`   ✅ 获取到 ${response.data.length} 条记录`)
  })
  
  tests.push(listTest)
  
  // 获取记录详情测试
  const detailTest = new IntegrationTest(
    '获取记录详情',
    '测试记录详情查询API'
  )
  
  await detailTest.run(async () => {
    if (!TEST_DATA.record.id) {
      throw new Error('需要先创建记录')
    }
    
    const api = new ApiClient(CONFIG.API_BASE_URL)
    const response = await api.get(`/records/${TEST_DATA.record.id}`)
    
    if (!response.success || response.data.id !== TEST_DATA.record.id) {
      throw new Error('获取记录详情失败')
    }
    
    console.log(`   ✅ 记录详情获取成功`)
  })
  
  tests.push(detailTest)
  
  return tests
}

// 笔记管理API测试
async function testNotesAPI() {
  const tests = []
  
  // 创建笔记测试
  const createTest = new IntegrationTest(
    '创建笔记',
    '测试笔记创建API'
  )
  
  await createTest.run(async () => {
    const api = new ApiClient(CONFIG.API_BASE_URL)
    const response = await api.post('/notes', TEST_DATA.note)
    
    if (!response.success || !response.data.id) {
      throw new Error('笔记创建失败')
    }
    
    console.log(`   ✅ 笔记创建成功，ID: ${response.data.id}`)
    TEST_DATA.note.id = response.data.id // 保存ID用于后续测试
  })
  
  tests.push(createTest)
  
  return tests
}

// AI智能整理API测试
async function testAIServices() {
  const tests = []
  
  // 文本解析测试
  const parseTest = new IntegrationTest(
    '文本解析',
    '测试多模态输入解析API'
  )
  
  await parseTest.run(async () => {
    const api = new ApiClient(CONFIG.API_BASE_URL)
    const testContent = '这是一个测试文本内容，用于验证解析功能。'
    
    const response = await api.post('/parse/text', {
      content: testContent
    })
    
    if (!response.success) {
      throw new Error('文本解析失败')
    }
    
    console.log(`   ✅ 文本解析成功，生成摘要: ${response.data.summary}`)
  })
  
  tests.push(parseTest)
  
  // AI智能整理测试
  const organizeTest = new IntegrationTest(
    'AI智能整理',
    '测试AI智能整理API'
  )
  
  await organizeTest.run(async () => {
    const api = new ApiClient(CONFIG.API_BASE_URL)
    
    const response = await api.post('/organize', {
      record_ids: TEST_DATA.record.id ? [TEST_DATA.record.id] : [],
      template: 'default',
      instructions: '请整理这些测试记录'
    })
    
    if (!response.success) {
      throw new Error('AI智能整理失败')
    }
    
    console.log(`   ✅ AI智能整理成功`)
  })
  
  tests.push(organizeTest)
  
  return tests
}

// 前端API服务测试
async function testFrontendAPIService() {
  const tests = []
  
  // 检查前端API服务文件
  const fileTest = new IntegrationTest(
    '前端API服务文件',
    '验证前端API服务文件存在且格式正确'
  )
  
  await fileTest.run(async () => {
    const apiServicePath = path.join(__dirname, 'src', 'services', 'api.ts')
    
    if (!fs.existsSync(apiServicePath)) {
      throw new Error('前端API服务文件不存在')
    }
    
    const content = fs.readFileSync(apiServicePath, 'utf8')
    
    // 检查是否包含必要的API方法
    const requiredMethods = [
      'getRecords',
      'createRecord', 
      'getNotes',
      'createNote',
      'parseContent',
      'organizeRecords'
    ]
    
    const missingMethods = requiredMethods.filter(method => 
      !content.includes(method)
    )
    
    if (missingMethods.length > 0) {
      throw new Error(`缺少API方法: ${missingMethods.join(', ')}`)
    }
    
    console.log(`   ✅ 前端API服务文件完整`)
  })
  
  tests.push(fileTest)
  
  return tests
}

// 数据流验证测试
async function testDataFlow() {
  const tests = []
  
  // 完整数据流测试：创建记录 → AI整理 → 生成笔记
  const flowTest = new IntegrationTest(
    '完整数据流',
    '测试从前端到后端的完整数据流'
  )
  
  await flowTest.run(async () => {
    const api = new ApiClient(CONFIG.API_BASE_URL)
    
    // 1. 创建测试记录
    const recordResponse = await api.post('/records', TEST_DATA.record)
    if (!recordResponse.success) {
      throw new Error('数据流测试：记录创建失败')
    }
    
    const recordId = recordResponse.data.id
    console.log(`   ✅ 步骤1: 记录创建成功 (ID: ${recordId})`)
    
    // 2. AI智能整理
    const organizeResponse = await api.post('/organize', {
      record_ids: [recordId],
      template: 'default',
      instructions: '请整理测试记录'
    })
    
    if (!organizeResponse.success) {
      throw new Error('数据流测试：AI整理失败')
    }
    
    console.log(`   ✅ 步骤2: AI整理成功`)
    
    // 3. 创建笔记
    const noteResponse = await api.post('/notes', {
      title: '数据流测试笔记',
      content: organizeResponse.data.content || '# 测试笔记',
      tags: ['测试', '数据流']
    })
    
    if (!noteResponse.success) {
      throw new Error('数据流测试：笔记创建失败')
    }
    
    console.log(`   ✅ 步骤3: 笔记创建成功 (ID: ${noteResponse.data.id})`)
    
    console.log(`   ✅ 完整数据流测试通过`)
  })
  
  tests.push(flowTest)
  
  return tests
}

// 错误处理测试
async function testErrorHandling() {
  const tests = []
  
  // 无效数据测试
  const invalidDataTest = new IntegrationTest(
    '无效数据处理',
    '测试API对无效数据的错误处理'
  )
  
  await invalidDataTest.run(async () => {
    const api = new ApiClient(CONFIG.API_BASE_URL)
    
    try {
      await api.post('/records', {
        // 缺少必要字段
        source_type: 'text'
        // 缺少content字段
      })
      
      throw new Error('应该返回错误但通过了')
    } catch (error) {
      if (error.response && error.response.status === 400) {
        console.log(`   ✅ 无效数据正确处理 (400错误)`)
      } else {
        throw new Error('无效数据测试失败')
      }
    }
  })
  
  tests.push(invalidDataTest)
  
  return tests
}

// 主测试函数
async function runIntegrationTests() {
  console.log('🚀 前后端集成测试开始\n')
  console.log(`📊 测试配置:`)
  console.log(`   后端API: ${CONFIG.API_BASE_URL}`)
  console.log(`   超时时间: ${CONFIG.TEST_TIMEOUT}ms`)
  console.log(`   最大重试: ${CONFIG.MAX_RETRIES}次\n`)
  
  const allTests = []
  
  try {
    // 1. 健康检查
    const healthTests = await testHealthCheck()
    allTests.push(healthTests)
    
    // 如果健康检查失败，跳过其他测试
    if (healthTests.result === 'failed') {
      console.log('❌ 后端服务不可用，跳过其他测试')
      
      const skippedTests = [
        new IntegrationTest('记录管理API', '后端不可用'),
        new IntegrationTest('笔记管理API', '后端不可用'),
        new IntegrationTest('AI服务API', '后端不可用'),
        new IntegrationTest('数据流验证', '后端不可用'),
        new IntegrationTest('错误处理', '后端不可用')
      ]
      
      skippedTests.forEach(test => test.skip('后端服务不可用'))
      allTests.push(...skippedTests)
      
    } else {
      // 2. 记录管理API测试
      const recordTests = await testRecordsAPI()
      allTests.push(...recordTests)
      
      // 3. 笔记管理API测试
      const noteTests = await testNotesAPI()
      allTests.push(...noteTests)
      
      // 4. AI服务测试
      const aiTests = await testAIServices()
      allTests.push(...aiTests)
      
      // 5. 前端API服务测试
      const frontendTests = await testFrontendAPIService()
      allTests.push(...frontendTests)
      
      // 6. 数据流验证
      const flowTests = await testDataFlow()
      allTests.push(...flowTests)
      
      // 7. 错误处理测试
      const errorTests = await testErrorHandling()
      allTests.push(...errorTests)
    }
    
  } catch (error) {
    console.log(`❌ 测试执行出错: ${error.message}`)
  }
  
  // 生成测试报告
  generateTestReport(allTests)
}

// 生成测试报告
function generateTestReport(tests) {
  console.log('\n' + '='.repeat(60))
  console.log('📋 前后端集成测试报告')
  console.log('='.repeat(60))
  
  // 统计结果
  console.log(`\n📊 测试统计:`)
  console.log(`   总测试数: ${testResults.total}`)
  console.log(`   通过: ${testResults.passed} ✅`)
  console.log(`   失败: ${testResults.failed} ❌`)
  console.log(`   跳过: ${testResults.skipped} ⚠️`)
  
  const passRate = Math.round((testResults.passed / testResults.total) * 100)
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
    console.log(`   ✅ 集成测试优秀！前后端集成良好。`)
  } else if (passRate >= 70) {
    console.log(`   ⚠️  集成测试良好，有部分问题需要修复。`)
  } else if (passRate >= 50) {
    console.log(`   ❌ 集成测试一般，需要重点关注集成问题。`)
  } else {
    console.log(`   💥 集成测试失败，前后端集成存在严重问题。`)
  }
  
  console.log(`\n💡 建议:`)
  if (testResults.failed > 0) {
    console.log(`   1. 检查后端服务是否正常运行`)
    console.log(`   2. 验证API接口的完整性和正确性`)
    console.log(`   3. 检查网络连接和防火墙设置`)
    console.log(`   4. 查看后端日志获取详细错误信息`)
  } else {
    console.log(`   ✅ 前后端集成良好，可以继续进行功能测试。`)
  }
  
  console.log(`\n✨ 前后端集成测试完成`)
}

// 运行测试
runIntegrationTests().catch(error => {
  console.error('测试执行失败:', error)
  process.exit(1)
})