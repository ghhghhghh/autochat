/**
 * Electron 预加载脚本
 * 通过contextBridge安全地暴露API给渲染进程
 */
import { contextBridge, ipcRenderer } from 'electron'

/**
 * 暴露给渲染进程的API
 */
const electronAPI = {
  /**
   * 获取应用版本
   */
  getAppVersion: () => ipcRenderer.invoke('get-app-version'),

  /**
   * 获取平台
   */
  getPlatform: () => ipcRenderer.invoke('get-platform'),

  /**
   * 检查后端状态
   */
  checkBackendStatus: () => ipcRenderer.invoke('check-backend-status'),

  /**
   * 重启后端
   */
  restartBackend: () => ipcRenderer.invoke('restart-backend'),

  /**
   * 切换平台BrowserView
   * @param key 平台标识
   * @param url 平台URL
   */
  switchPlatform: (key: string, url: string) => ipcRenderer.invoke('switch-platform', key, url),

  /**
   * 隐藏所有BrowserView（显示设置/脚本管理页面时）
   */
  hideBrowserViews: () => ipcRenderer.invoke('hide-browser-views'),

  /**
   * 获取当前活动平台
   */
  getCurrentPlatform: () => ipcRenderer.invoke('get-current-platform'),

  /**
   * 浏览器导航 - 后退
   */
  goBack: () => ipcRenderer.invoke('go-back'),

  /**
   * 浏览器导航 - 前进
   */
  goForward: () => ipcRenderer.invoke('go-forward'),

  /**
   * 浏览器导航 - 刷新
   */
  refreshPage: () => ipcRenderer.invoke('refresh-page'),

  /**
   * 浏览器导航 - 导航到指定URL
   */
  navigateTo: (url: string) => ipcRenderer.invoke('navigate-to', url),

  /**
   * 获取导航状态（当前URL、是否可前进后退）
   */
  getNavigationState: () => ipcRenderer.invoke('get-navigation-state'),

  /**
   * 监听Python事件
   */
  onPythonEvent: (callback: (event: any, data: any) => void) => {
    ipcRenderer.on('python-event', callback)
    return () => {
      ipcRenderer.removeListener('python-event', callback)
    }
  },

  /**
   * 发送验证码输入
   */
  sendCaptchaInput: (scriptId: number, input: string) => {
    ipcRenderer.send('captcha-input', scriptId, input)
  },

  /**
   * 通知登录过期
   */
  notifyLoginExpired: (platformKey: string) => {
    ipcRenderer.send('login-expired', platformKey)
  },
}

// 暴露到window对象
contextBridge.exposeInMainWorld('electronAPI', electronAPI)

// 类型声明
export type ElectronAPI = typeof electronAPI
