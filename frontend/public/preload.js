const { contextBridge, ipcRenderer } = require('electron')

// 暴露安全的API给渲染进程
contextBridge.exposeInMainWorld('electronAPI', {
  // 文件对话框
  openFile: () => ipcRenderer.invoke('dialog:openFile'),
  saveFile: (defaultFilename) => ipcRenderer.invoke('dialog:saveFile', defaultFilename),
  
  // 应用信息
  getVersion: () => ipcRenderer.invoke('app:getVersion'),
  getPlatform: () => ipcRenderer.invoke('app:getPlatform'),
  
  // 窗口控制
  minimizeWindow: () => ipcRenderer.invoke('window:minimize'),
  maximizeWindow: () => ipcRenderer.invoke('window:maximize'),
  closeWindow: () => ipcRenderer.invoke('window:close'),
  
  // 剪贴板操作
  writeText: (text) => ipcRenderer.invoke('clipboard:writeText', text),
  readText: () => ipcRenderer.invoke('clipboard:readText'),
  // 剪贴板图片操作
  readImage: () => ipcRenderer.invoke('clipboard:readImage'),
  writeImage: (dataUrl) => ipcRenderer.invoke('clipboard:writeImage', dataUrl),
  hasImage: () => ipcRenderer.invoke('clipboard:hasImage'),
  
  // 菜单事件监听
  onMenuEvent: (callback) => {
    const validChannels = [
      'menu-new-record',
      'menu-new-note', 
      'menu-import-records',
      'menu-export-notes'
    ]
    
    const subscription = (event, channel) => {
      if (validChannels.includes(channel)) {
        callback(channel)
      }
    }
    
    ipcRenderer.on('menu-event', subscription)
    
    // 返回清理函数
    return () => {
      ipcRenderer.removeListener('menu-event', subscription)
    }
  },
  
  // 系统通知
  showNotification: (title, body) => {
    if (Notification.permission === 'granted') {
      new Notification(title, { body })
    }
  },
  
  // 请求通知权限
  requestNotificationPermission: async () => {
    if (Notification.permission === 'default') {
      return await Notification.requestPermission()
    }
    return Notification.permission
  }
})

// 暴露Node.js模块（谨慎使用）
contextBridge.exposeInMainWorld('nodeAPI', {
  // 路径操作
  path: {
    join: (...paths) => require('path').join(...paths),
    basename: (path) => require('path').basename(path),
    dirname: (path) => require('path').dirname(path),
    extname: (path) => require('path').extname(path)
  },
  
  // 文件系统操作（只读操作）
  fs: {
    readFile: (path, encoding) => {
      return new Promise((resolve, reject) => {
        require('fs').readFile(path, encoding, (err, data) => {
          if (err) reject(err)
          else resolve(data)
        })
      })
    },
    
    exists: (path) => {
      return new Promise((resolve) => {
        require('fs').exists(path, resolve)
      })
    },
    
    stat: (path) => {
      return new Promise((resolve, reject) => {
        require('fs').stat(path, (err, stats) => {
          if (err) reject(err)
          else resolve(stats)
        })
      })
    }
  }
})

// 暴露环境变量
contextBridge.exposeInMainWorld('env', {
  NODE_ENV: process.env.NODE_ENV,
  IS_DEV: process.env.NODE_ENV === 'development',
  IS_PROD: process.env.NODE_ENV === 'production'
})

// 控制台警告（开发环境）
if (process.env.NODE_ENV === 'development') {
  console.log('Electron preload script loaded')
}