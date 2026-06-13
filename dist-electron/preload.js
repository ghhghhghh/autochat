"use strict";
const electron = require("electron");
const electronAPI = {
  /**
   * 获取应用版本
   */
  getAppVersion: () => electron.ipcRenderer.invoke("get-app-version"),
  /**
   * 获取平台
   */
  getPlatform: () => electron.ipcRenderer.invoke("get-platform"),
  /**
   * 检查后端状态
   */
  checkBackendStatus: () => electron.ipcRenderer.invoke("check-backend-status"),
  /**
   * 重启后端
   */
  restartBackend: () => electron.ipcRenderer.invoke("restart-backend"),
  /**
   * 切换平台BrowserView
   * @param key 平台标识
   * @param url 平台URL
   */
  switchPlatform: (key, url) => electron.ipcRenderer.invoke("switch-platform", key, url),
  /**
   * 隐藏所有BrowserView（显示设置/脚本管理页面时）
   */
  hideBrowserViews: () => electron.ipcRenderer.invoke("hide-browser-views"),
  /**
   * 获取当前活动平台
   */
  getCurrentPlatform: () => electron.ipcRenderer.invoke("get-current-platform"),
  /**
   * 浏览器导航 - 后退
   */
  goBack: () => electron.ipcRenderer.invoke("go-back"),
  /**
   * 浏览器导航 - 前进
   */
  goForward: () => electron.ipcRenderer.invoke("go-forward"),
  /**
   * 浏览器导航 - 刷新
   */
  refreshPage: () => electron.ipcRenderer.invoke("refresh-page"),
  /**
   * 浏览器导航 - 导航到指定URL
   */
  navigateTo: (url) => electron.ipcRenderer.invoke("navigate-to", url),
  /**
   * 获取导航状态（当前URL、是否可前进后退）
   */
  getNavigationState: () => electron.ipcRenderer.invoke("get-navigation-state"),
  /**
   * 监听Python事件
   */
  onPythonEvent: (callback) => {
    electron.ipcRenderer.on("python-event", callback);
    return () => {
      electron.ipcRenderer.removeListener("python-event", callback);
    };
  },
  /**
   * 发送验证码输入
   */
  sendCaptchaInput: (scriptId, input) => {
    electron.ipcRenderer.send("captcha-input", scriptId, input);
  },
  /**
   * 通知登录过期
   */
  notifyLoginExpired: (platformKey) => {
    electron.ipcRenderer.send("login-expired", platformKey);
  }
};
electron.contextBridge.exposeInMainWorld("electronAPI", electronAPI);
//# sourceMappingURL=preload.js.map
