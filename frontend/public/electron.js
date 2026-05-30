const { app, BrowserWindow, Menu, ipcMain, dialog, shell } = require('electron')
const path = require('path')
const isDev = process.env.NODE_ENV === 'development'

class AppWindow {
  constructor() {
    this.mainWindow = null
    this.createWindow()
    this.setupMenu()
    this.setupIpcHandlers()
  }

  createWindow() {
    this.mainWindow = new BrowserWindow({
      width: 1200,
      height: 800,
      minWidth: 800,
      minHeight: 600,
      webPreferences: {
        nodeIntegration: false,
        contextIsolation: true,
        enableRemoteModule: false,
        preload: path.join(__dirname, 'preload.js'),
        webSecurity: !isDev
      },
      icon: path.join(__dirname, 'icon.png'),
      titleBarStyle: 'default',
      show: false
    })

    // 加载应用
    const startUrl = isDev 
      ? 'http://localhost:5173' 
      : `file://${path.join(__dirname, '../dist/index.html')}`
    
    this.mainWindow.loadURL(startUrl)

    // 开发模式下打开开发者工具
    if (isDev) {
      this.mainWindow.webContents.openDevTools()
    }

    // 窗口准备好后显示
    this.mainWindow.once('ready-to-show', () => {
      this.mainWindow.show()
    })

    // 处理窗口关闭
    this.mainWindow.on('closed', () => {
      this.mainWindow = null
    })

    // 处理外部链接
    this.mainWindow.webContents.setWindowOpenHandler(({ url }) => {
      shell.openExternal(url)
      return { action: 'deny' }
    })
  }

  setupMenu() {
    const template = [
      {
        label: '文件',
        submenu: [
          {
            label: '新建记录',
            accelerator: 'CmdOrCtrl+N',
            click: () => {
              this.mainWindow.webContents.send('menu-new-record')
            }
          },
          {
            label: '新建笔记',
            accelerator: 'CmdOrCtrl+Shift+N',
            click: () => {
              this.mainWindow.webContents.send('menu-new-note')
            }
          },
          { type: 'separator' },
          {
            label: '导入记录',
            click: () => {
              this.mainWindow.webContents.send('menu-import-records')
            }
          },
          {
            label: '导出笔记',
            click: () => {
              this.mainWindow.webContents.send('menu-export-notes')
            }
          },
          { type: 'separator' },
          {
            label: '退出',
            accelerator: process.platform === 'darwin' ? 'Cmd+Q' : 'Ctrl+Q',
            click: () => {
              app.quit()
            }
          }
        ]
      },
      {
        label: '编辑',
        submenu: [
          { role: 'undo', label: '撤销' },
          { role: 'redo', label: '重做' },
          { type: 'separator' },
          { role: 'cut', label: '剪切' },
          { role: 'copy', label: '复制' },
          { role: 'paste', label: '粘贴' },
          { role: 'selectall', label: '全选' }
        ]
      },
      {
        label: '视图',
        submenu: [
          { role: 'reload', label: '重新加载' },
          { role: 'forceReload', label: '强制重新加载' },
          { role: 'toggleDevTools', label: '开发者工具' },
          { type: 'separator' },
          { role: 'resetZoom', label: '实际大小' },
          { role: 'zoomIn', label: '放大' },
          { role: 'zoomOut', label: '缩小' },
          { type: 'separator' },
          { role: 'togglefullscreen', label: '切换全屏' }
        ]
      },
      {
        label: '窗口',
        submenu: [
          { role: 'minimize', label: '最小化' },
          { role: 'close', label: '关闭' }
        ]
      },
      {
        label: '帮助',
        submenu: [
          {
            label: '关于',
            click: () => {
              dialog.showMessageBox(this.mainWindow, {
                type: 'info',
                title: '关于',
                message: '课程笔记自动整理系统',
                detail: '版本 1.0.0\n基于AI的智能笔记整理工具\n开发者: 王平科'
              })
            }
          },
          {
            label: '使用指南',
            click: () => {
              shell.openExternal('https://github.com/your-repo/docs')
            }
          }
        ]
      }
    ]

    // macOS特定的菜单调整
    if (process.platform === 'darwin') {
      template.unshift({
        label: app.getName(),
        submenu: [
          { role: 'about', label: '关于' },
          { type: 'separator' },
          { role: 'services', label: '服务' },
          { type: 'separator' },
          { role: 'hide', label: '隐藏' },
          { role: 'hideothers', label: '隐藏其他' },
          { role: 'unhide', label: '显示全部' },
          { type: 'separator' },
          { role: 'quit', label: '退出' }
        ]
      })
    }

    const menu = Menu.buildFromTemplate(template)
    Menu.setApplicationMenu(menu)
  }

  setupIpcHandlers() {
    // 文件操作相关处理器
    ipcMain.handle('dialog:openFile', async () => {
      const result = await dialog.showOpenDialog(this.mainWindow, {
        properties: ['openFile'],
        filters: [
          { name: '文档', extensions: ['pdf', 'doc', 'docx', 'txt'] },
          { name: '图片', extensions: ['jpg', 'jpeg', 'png', 'gif'] },
          { name: '所有文件', extensions: ['*'] }
        ]
      })
      
      if (!result.canceled && result.filePaths.length > 0) {
        return result.filePaths[0]
      }
      return null
    })

    ipcMain.handle('dialog:saveFile', async (event, defaultFilename) => {
      const result = await dialog.showSaveDialog(this.mainWindow, {
        defaultPath: defaultFilename,
        filters: [
          { name: 'Markdown文件', extensions: ['md'] },
          { name: '文本文件', extensions: ['txt'] },
          { name: '所有文件', extensions: ['*'] }
        ]
      })
      
      if (!result.canceled) {
        return result.filePath
      }
      return null
    })

    // 系统信息
    ipcMain.handle('app:getVersion', () => {
      return app.getVersion()
    })

    ipcMain.handle('app:getPlatform', () => {
      return process.platform
    })

    // 窗口控制
    ipcMain.handle('window:minimize', () => {
      this.mainWindow.minimize()
    })

    ipcMain.handle('window:maximize', () => {
      if (this.mainWindow.isMaximized()) {
        this.mainWindow.unmaximize()
      } else {
        this.mainWindow.maximize()
      }
    })

    ipcMain.handle('window:close', () => {
      this.mainWindow.close()
    })

    // 剪贴板操作
    ipcMain.handle('clipboard:writeText', (event, text) => {
      require('electron').clipboard.writeText(text)
    })

    ipcMain.handle('clipboard:readText', () => {
      return require('electron').clipboard.readText()
    })

    // 剪贴板图片操作
    ipcMain.handle('clipboard:readImage', () => {
      const { clipboard, nativeImage } = require('electron')
      const image = clipboard.readImage()
      if (image.isEmpty()) {
        return null
      }
      const pngBuffer = image.toPNG()
      const base64 = pngBuffer.toString('base64')
      return `data:image/png;base64,${base64}`
    })

    ipcMain.handle('clipboard:writeImage', (event, dataUrl) => {
      const { clipboard, nativeImage } = require('electron')
      const image = nativeImage.createFromDataURL(dataUrl)
      clipboard.writeImage(image)
    })

    // 检查剪贴板中是否有图片
    ipcMain.handle('clipboard:hasImage', () => {
      const { clipboard } = require('electron')
      const image = clipboard.readImage()
      return !image.isEmpty()
    })
  }
}

// 应用事件处理
app.whenReady().then(() => {
  new AppWindow()

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      new AppWindow()
    }
  })
})

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit()
  }
})

// 安全设置
app.on('web-contents-created', (event, contents) => {
  contents.on('new-window', (event, navigationUrl) => {
    event.preventDefault()
    shell.openExternal(navigationUrl)
  })
})

// 阻止导航到外部URL
app.on('web-contents-created', (event, contents) => {
  contents.on('will-navigate', (event, navigationUrl) => {
    const parsedUrl = new URL(navigationUrl)
    
    if (parsedUrl.origin !== 'http://localhost:5173' && !isDev) {
      event.preventDefault()
    }
  })
})