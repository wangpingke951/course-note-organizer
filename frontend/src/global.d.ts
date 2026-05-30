// Electron API 类型声明（通过 preload.js 暴露到 window）
interface ElectronAPI {
  openFile: () => Promise<string | null>
  saveFile: (defaultFilename?: string) => Promise<string | null>
  getVersion: () => Promise<string>
  getPlatform: () => Promise<string>
  minimizeWindow: () => Promise<void>
  maximizeWindow: () => Promise<void>
  closeWindow: () => Promise<void>
  writeText: (text: string) => Promise<void>
  readText: () => Promise<string>
  readImage: () => Promise<string | null>
  writeImage: (dataUrl: string) => Promise<void>
  hasImage: () => Promise<boolean>
  onMenuEvent: (callback: (channel: string) => void) => () => void
  showNotification: (title: string, body: string) => void
  requestNotificationPermission: () => Promise<NotificationPermission>
}

interface NodeAPI {
  path: {
    join: (...paths: string[]) => string
    basename: (path: string) => string
    dirname: (path: string) => string
    extname: (path: string) => string
  }
  fs: {
    readFile: (path: string, encoding?: string) => Promise<string>
    exists: (path: string) => Promise<boolean>
    stat: (path: string) => Promise<any>
  }
}

interface EnvAPI {
  NODE_ENV: string
  IS_DEV: boolean
  IS_PROD: boolean
}

declare global {
  interface Window {
    electronAPI?: ElectronAPI
    nodeAPI?: NodeAPI
    env?: EnvAPI
  }
}

export {}
