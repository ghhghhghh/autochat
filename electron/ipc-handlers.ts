/**
 * IPC处理器
 * 处理渲染进程的请求
 */
import { ipcMain } from 'electron';
import { BrowserViewManager } from './browser-view-manager';
import { PythonManager } from './python-manager';

interface IpcHandlerDeps {
  getMainWindow: () => Electron.BrowserWindow | null;
  getBrowserViewManager: () => BrowserViewManager | null;
  getPythonManager: () => PythonManager | null;
}

/**
 * 设置IPC处理器
 */
export function setupIpcHandlers(deps: IpcHandlerDeps): void {
  const { getMainWindow, getBrowserViewManager, getPythonManager } = deps;

  /**
   * 切换平台
   */
  ipcMain.handle('switch-platform', async (_event, key: string) => {
    const bvm = getBrowserViewManager();
    if (bvm) {
      bvm.showView(key);
    }
  });

  /**
   * 获取应用配置
   */
  ipcMain.handle('get-app-config', async () => {
    return {
      pythonPort: 5000,
      cdpPort: 9222,
      dataDir: process.env.APPDATA || process.env.HOME || '',
    };
  });

  /**
   * 获取平台列表（从Python后端获取）
   */
  ipcMain.handle('get-platforms', async () => {
    const pm = getPythonManager();
    if (!pm) return { platforms: [] };

    try {
      const response = await pm.fetch('/api/v1/platforms');
      return response.data;
    } catch (error) {
      console.error('获取平台列表失败:', error);
      return { platforms: [] };
    }
  });

  /**
   * 获取Python后端状态
   */
  ipcMain.handle('get-python-status', async () => {
    const pm = getPythonManager();
    return {
      running: pm?.isRunning() || false,
      pid: pm?.getPid(),
    };
  });

  /**
   * 重启Python后端
   */
  ipcMain.handle('restart-python', async () => {
    const pm = getPythonManager();
    if (pm) {
      await pm.restart();
    }
  });

  /**
   * 转发验证码输入到Python
   */
  ipcMain.on('captcha-input', async (_event, scriptId: number, input: string) => {
    const pm = getPythonManager();
    if (pm) {
      try {
        await pm.post(`/api/v1/scripts/captcha/${scriptId}`, { captcha_text: input });
      } catch (error) {
        console.error('发送验证码输入失败:', error);
      }
    }
  });

  /**
   * 通知登录过期
   */
  ipcMain.on('login-expired', async (_event, platformKey: string) => {
    const pm = getPythonManager();
    if (pm) {
      try {
        // 通过WebSocket发送事件
        pm.sendWebSocketEvent('platform:login_expired', { platform_key: platformKey });
      } catch (error) {
        console.error('通知登录过期失败:', error);
      }
    }
  });
}
