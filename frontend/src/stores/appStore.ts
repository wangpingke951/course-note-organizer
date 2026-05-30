
import { create } from 'zustand'
import { persist } from 'zustand/middleware'

interface ApiKeys {
  deepseek?: string
  zhipu?: string
  xinghuo?: string
  wenxin?: string
}

interface AppState {
  // 主题设置
  darkMode: boolean
  setDarkMode: (darkMode: boolean) => void

  // 用户设置
  currentUser: any | null
  setCurrentUser: (user: any) => void

  // 应用状态
  loading: boolean
  setLoading: (loading: boolean) => void

  // 侧边栏状态
  sidebarCollapsed: boolean
  setSidebarCollapsed: (collapsed: boolean) => void

  // 全局通知
  notifications: Notification[]
  addNotification: (notification: Notification) => void
  removeNotification: (id: string) => void
  clearNotifications: () => void

  // AI模型设置
  selectedModel: string
  setSelectedModel: (model: string) => void

  // 模板设置
  selectedTemplate: string
  setSelectedTemplate: (template: string) => void

  // 生成参数
  maxTokens: number
  setMaxTokens: (maxTokens: number) => void
  temperature: number
  setTemperature: (temperature: number) => void

  // API密钥
  apiKeys: ApiKeys
  setApiKey: (provider: keyof ApiKeys, key: string) => void

  // 界面设置
  language: string
  setLanguage: (language: string) => void
  fontSize: string
  setFontSize: (fontSize: string) => void
}

interface Notification {
  id: string
  type: 'success' | 'error' | 'warning' | 'info'
  title: string
  message: string
  timestamp: number
  duration?: number
}

export const useAppStore = create<AppState>()(
  persist(
    (set: (state: Partial<AppState>) => void, get: () => AppState) => ({
      // 主题设置
      darkMode: false,
      setDarkMode: (darkMode: boolean) => set({ darkMode }),
      
      // 用户设置
      currentUser: null,
      setCurrentUser: (user: any) => set({ currentUser: user }),
      
      // 应用状态
      loading: false,
      setLoading: (loading: boolean) => set({ loading }),
      
      // 侧边栏状态
      sidebarCollapsed: false,
      setSidebarCollapsed: (sidebarCollapsed: boolean) => set({ sidebarCollapsed }),
      
      // 全局通知
      notifications: [],
      addNotification: (notification: Omit<Notification, 'id' | 'timestamp'>) => {
        const newNotification: Notification = {
          ...notification,
          id: Math.random().toString(36).substr(2, 9),
          timestamp: Date.now(),
        }
        set({ notifications: [...get().notifications, newNotification] })
      },
      removeNotification: (id: string) => {
        set({ notifications: get().notifications.filter(n => n.id !== id) })
      },
      clearNotifications: () => set({ notifications: [] }),
      
      // AI模型设置
      selectedModel: 'deepseek-v4-flash',
      setSelectedModel: (selectedModel: string) => set({ selectedModel }),

      // 模板设置
      selectedTemplate: 'default',
      setSelectedTemplate: (selectedTemplate: string) => set({ selectedTemplate }),

      // 生成参数
      maxTokens: 1000,
      setMaxTokens: (maxTokens: number) => set({ maxTokens }),
      temperature: 0.7,
      setTemperature: (temperature: number) => set({ temperature }),

      // API密钥
      apiKeys: {},
      setApiKey: (provider: keyof ApiKeys, key: string) =>
        set({ apiKeys: { ...get().apiKeys, [provider]: key } }),

      // 界面设置
      language: 'zh-CN',
      setLanguage: (language: string) => set({ language }),
      fontSize: 'medium',
      setFontSize: (fontSize: string) => set({ fontSize }),
    }),
    {
      name: 'app-storage',
      partialize: (state) => ({
        darkMode: state.darkMode,
        selectedModel: state.selectedModel,
        selectedTemplate: state.selectedTemplate,
        maxTokens: state.maxTokens,
        temperature: state.temperature,
        apiKeys: state.apiKeys,
        language: state.language,
        fontSize: state.fontSize,
      }),
    }
  )
)