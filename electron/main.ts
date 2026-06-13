/**
 * Electron 主进程入口
 */
import { app, BrowserWindow, BrowserView, ipcMain, session } from 'electron'
import { join } from 'path'
import { spawn, ChildProcess } from 'child_process'
import * as http from 'http'

console.log('[Main] Starting Electron app...')
console.log('[Main] App is packaged:', app.isPackaged)
console.log('[Main] __dirname:', __dirname)
console.log('[Main] VITE_DEV_SERVER_URL:', process.env['VITE_DEV_SERVER_URL'])

let mainWindow: BrowserWindow | null = null
let backendProcess: ChildProcess | null = null

// BrowserView管理
const viewPool = new Map<string, BrowserView>()
let currentViewKey: string | null = null

// 布局常量
const LEFT_NAV_WIDTH = 60
const TOP_BAR_HEIGHT = 48
const TOOLBAR_HEIGHT = 40

/**
 * 安全的日志输出
 */
function safeLog(...args: any[]) {
  try {
    console.log(...args)
  } catch (e) {
    // 忽略管道错误
  }
}

function safeError(...args: any[]) {
  try {
    console.error(...args)
  } catch (e) {
    // 忽略管道错误
  }
}

/**
 * 等待后端就绪
 */
async function waitForBackendReady(maxAttempts = 30, interval = 1000): Promise<boolean> {
  for (let attempt = 1; attempt <= maxAttempts; attempt++) {
    try {
      const response = await new Promise<{ statusCode: number } | null>((resolve) => {
        const req = http.get('http://127.0.0.1:5000/health', (res: any) => {
          resolve({ statusCode: res.statusCode })
        })
        req.on('error', () => resolve(null))
        req.setTimeout(2000, () => {
          req.destroy()
          resolve(null)
        })
      })

      if (response && response.statusCode === 200) {
        safeLog('[Backend] Backend is ready after', attempt, 'attempts')
        return true
      }
    } catch {}

    safeLog(`[Backend] Waiting for backend to be ready... (${attempt}/${maxAttempts})`)
    await new Promise(resolve => setTimeout(resolve, interval))
  }

  return false
}

/**
 * 启动Python后端
 */
async function startBackendServer(): Promise<boolean> {
  try {
    safeLog('[Backend] Starting backend server...')

    let backendScriptPath: string
    if (app.isPackaged) {
      backendScriptPath = join(process.resourcesPath, 'python_backend', 'main.py')
    } else {
      backendScriptPath = join(process.cwd(), 'python_backend', 'main.py')
    }

    safeLog('[Backend] Backend script:', backendScriptPath)

    // 启动后端服务器
    backendProcess = spawn('python', [backendScriptPath, '--host', '127.0.0.1', '--port', '5000'], {
      env: {
        ...process.env,
        PYTHONUNBUFFERED: '1',
        PYTHONIOENCODING: 'utf-8',
      },
      stdio: 'ignore',
      windowsHide: true,
    })

    backendProcess.on('error', (error) => {
      safeError('[Backend] Process error:', error.message)
      backendProcess = null
    })

    backendProcess.on('exit', (code) => {
      safeLog('[Backend] Process exited with code:', code)
      backendProcess = null
    })

    // 等待后端启动
    const isReady = await waitForBackendReady()
    if (!isReady) {
      safeError('[Backend] Backend failed to start within timeout')
      return false
    }

    safeLog('[Backend] Backend server started successfully')
    return true

  } catch (error) {
    safeError('[Backend] Failed to start backend server:', error)
    return false
  }
}

/**
 * 停止后端服务器
 */
function stopBackendServer(): void {
  if (backendProcess) {
    safeLog('[Backend] Stopping backend server...')
    backendProcess.kill()
    backendProcess = null
    safeLog('[Backend] Backend server stopped')
  }
}

/**
 * 计算BrowserView的bounds
 */
function calculateViewBounds(): { x: number; y: number; width: number; height: number } {
  if (!mainWindow) {
    return { x: LEFT_NAV_WIDTH, y: TOP_BAR_HEIGHT + TOOLBAR_HEIGHT, width: 800, height: 600 }
  }
  const bounds = mainWindow.getContentBounds()
  return {
    x: LEFT_NAV_WIDTH,
    y: TOP_BAR_HEIGHT + TOOLBAR_HEIGHT,
    width: bounds.width - LEFT_NAV_WIDTH,
    height: bounds.height - TOP_BAR_HEIGHT - TOOLBAR_HEIGHT,
  }
}

/**
 * 创建BrowserView
 */
function createView(key: string, url: string): BrowserView {
  safeLog(`[BrowserView] Creating view for ${key}: ${url}`)

  // 创建独立session
  const ses = session.fromPartition(`persist:${key}`)

  const view = new BrowserView({
    webPreferences: {
      session: ses,
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: false,
      // 启用远程调试
      webSecurity: false,
    },
  })

  // 加载URL
  view.webContents.loadURL(url)

  // 启用CDP调试端口（供Playwright MCP使用）
  view.webContents.debugger.attach('1.3')
  safeLog(`[BrowserView] Debugger attached for ${key}`)

  // 监听标题变化检测登录状态
  view.webContents.on('page-title-updated', (_event, title) => {
    if (title.includes('登录') || title.includes('login')) {
      safeLog(`[BrowserView] Login page detected for ${key}`)
      // 通知渲染进程
      mainWindow?.webContents.send('python-event', {
        event: 'platform:login_expired',
        data: { platform_key: key },
      })
    }
  })

  // 保存到池
  viewPool.set(key, view)

  return view
}

/**
 * 显示指定平台的BrowserView
 */
function showView(key: string): void {
  safeLog(`[BrowserView] Showing view for ${key}`)

  // 隐藏当前view
  if (currentViewKey && currentViewKey !== key) {
    const currentView = viewPool.get(currentViewKey)
    if (currentView && mainWindow) {
      try {
        mainWindow.removeBrowserView(currentView)
      } catch (e) {
        // 忽略
      }
    }
  }

  // 获取或创建新view
  let view = viewPool.get(key)
  if (!view) {
    // 从渲染进程获取平台信息
    safeLog(`[BrowserView] View not found for ${key}, will be created when platform info is available`)
    return
  }

  // 显示新view
  if (mainWindow) {
    mainWindow.addBrowserView(view)
    view.setBounds(calculateViewBounds())
    currentViewKey = key
  }
}

/**
 * 隐藏所有BrowserView
 */
function hideAllViews(): void {
  if (!mainWindow) return

  viewPool.forEach((view) => {
    try {
      mainWindow!.removeBrowserView(view)
    } catch (e) {
      // 忽略
    }
  })
  currentViewKey = null
}

/**
 * 更新所有BrowserView的bounds
 */
function updateViewBounds(): void {
  const bounds = calculateViewBounds()
  viewPool.forEach((view) => {
    try {
      view.setBounds(bounds)
    } catch (e) {
      // 忽略
    }
  })
}

/**
 * 创建主窗口
 */
function createWindow(): void {
  safeLog('[Main] Creating window...')

  mainWindow = new BrowserWindow({
    width: 1280,
    height: 800,
    minWidth: 1024,
    minHeight: 680,
    show: false,
    autoHideMenuBar: true,
    webPreferences: {
      preload: join(__dirname, 'preload.js'),
      sandbox: false,
      contextIsolation: true,
      nodeIntegration: false,
    },
  })

  mainWindow.on('ready-to-show', () => {
    safeLog('[Main] Window ready to show')
    mainWindow?.show()
  })

  // 窗口关闭事件
  mainWindow.on('close', () => {
    safeLog('[Main] Window closing')
  })

  mainWindow.on('closed', () => {
    safeLog('[Main] Window closed')
    mainWindow = null
    // 清理所有BrowserView
    viewPool.forEach((view) => {
      try {
        view.webContents.close()
      } catch (e) {
        // 忽略
      }
    })
    viewPool.clear()
  })

  // 窗口大小变化时更新BrowserView bounds
  mainWindow.on('resize', () => {
    updateViewBounds()
  })

  // 处理渲染进程崩溃
  mainWindow.webContents.on('render-process-gone', (_event, details) => {
    safeError('[Main] Render process gone:', details)
  })

  // 处理页面加载失败
  mainWindow.webContents.on('did-fail-load', (_event, errorCode, errorDescription) => {
    safeError('[Main] Failed to load:', errorCode, errorDescription)
  })

  // 加载页面
  const rendererUrl = process.env['VITE_DEV_SERVER_URL']
  if (rendererUrl) {
    safeLog('[Main] Loading URL:', rendererUrl)
    mainWindow.loadURL(rendererUrl)
  } else {
    const filePath = join(__dirname, '../dist/index.html')
    safeLog('[Main] Loading file:', filePath)
    mainWindow.loadFile(filePath)
  }
}

// 单实例锁
const gotTheLock = app.requestSingleInstanceLock()

if (!gotTheLock) {
  safeLog('[Main] Another instance is already running, quitting...')
  app.quit()
} else {
  app.on('second-instance', () => {
    if (mainWindow) {
      if (mainWindow.isMinimized()) mainWindow.restore()
      mainWindow.focus()
    }
  })
}

app.whenReady().then(async () => {
  safeLog('[Main] App ready')

  // 启动后端服务器
  await startBackendServer()

  createWindow()

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow()
    }
  })
}).catch((error) => {
  safeError('[Main] Error on ready:', error)
})

app.on('window-all-closed', () => {
  safeLog('[Main] Window all closed')

  // 停止后端服务器
  stopBackendServer()

  if (process.platform !== 'darwin') {
    app.quit()
  }
})

// ==================== IPC 处理 ====================

/**
 * 获取应用版本
 */
ipcMain.handle('get-app-version', () => {
  return app.getVersion()
})

/**
 * 获取平台
 */
ipcMain.handle('get-platform', () => {
  return process.platform
})

/**
 * 检查后端状态
 */
ipcMain.handle('check-backend-status', () => {
  return {
    isRunning: backendProcess !== null,
  }
})

/**
 * 重启后端
 */
ipcMain.handle('restart-backend', async () => {
  try {
    stopBackendServer()
    await new Promise(resolve => setTimeout(resolve, 1000))
    const success = await startBackendServer()
    return { success, message: success ? '后端服务器已重启' : '后端服务器重启失败' }
  } catch (error) {
    return { success: false, message: `重启失败: ${(error as Error).message}` }
  }
})

/**
 * 切换平台BrowserView
 */
ipcMain.handle('switch-platform', (_event, key: string, url: string) => {
  safeLog(`[IPC] Switch platform: ${key}, url: ${url}`)

  // 如果view不存在，创建它
  if (!viewPool.has(key) && url) {
    createView(key, url)
  }

  showView(key)
  return { success: true }
})

/**
 * 隐藏所有BrowserView（显示设置/脚本管理页面时）
 */
ipcMain.handle('hide-browser-views', () => {
  safeLog('[IPC] Hide all browser views')
  hideAllViews()
  return { success: true }
})

/**
 * 获取当前活动平台
 */
ipcMain.handle('get-current-platform', () => {
  return { key: currentViewKey }
})

/**
 * 获取当前活动BrowserView
 */
function getCurrentView(): BrowserView | null {
  if (!currentViewKey) return null
  return viewPool.get(currentViewKey) || null
}

/**
 * 后退
 */
ipcMain.handle('go-back', () => {
  const view = getCurrentView()
  if (view && view.webContents.canGoBack()) {
    view.webContents.goBack()
    return { success: true }
  }
  return { success: false }
})

/**
 * 前进
 */
ipcMain.handle('go-forward', () => {
  const view = getCurrentView()
  if (view && view.webContents.canGoForward()) {
    view.webContents.goForward()
    return { success: true }
  }
  return { success: false }
})

/**
 * 刷新页面
 */
ipcMain.handle('refresh-page', () => {
  const view = getCurrentView()
  if (view) {
    view.webContents.reload()
    return { success: true }
  }
  return { success: false }
})

/**
 * 导航到指定URL
 */
ipcMain.handle('navigate-to', (_event, url: string) => {
  safeLog(`[IPC] Navigate to: ${url}`)
  const view = getCurrentView()
  if (view) {
    view.webContents.loadURL(url)
    return { success: true }
  }
  return { success: false }
})

/**
 * 获取导航状态（当前URL、是否可前进后退）
 */
ipcMain.handle('get-navigation-state', () => {
  const view = getCurrentView()
  if (view) {
    return {
      url: view.webContents.getURL(),
      canGoBack: view.webContents.canGoBack(),
      canGoForward: view.webContents.canGoForward(),
    }
  }
  return {
    url: '',
    canGoBack: false,
    canGoForward: false,
  }
})
