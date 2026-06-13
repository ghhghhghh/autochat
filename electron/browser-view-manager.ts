/**
 * BrowserView管理器
 * 管理多个平台的BrowserView实例
 */
import { BrowserView, BrowserWindow, session } from 'electron';

interface BrowserViewEntry {
  view: BrowserView;
  bounds: { x: number; y: number; width: number; height: number };
  url: string;
}

interface BrowserViewManagerOptions {
  cdpPort: number;
}

export class BrowserViewManager {
  private mainWindow: BrowserWindow;
  private viewPool: Map<string, BrowserViewEntry> = new Map();
  private currentKey: string | null = null;
  private options: BrowserViewManagerOptions;

  constructor(mainWindow: BrowserWindow, options: BrowserViewManagerOptions) {
    this.mainWindow = mainWindow;
    this.options = options;

    // 监听窗口大小变化
    this.mainWindow.on('resize', () => this.updateAllBounds());
  }

  /**
   * 创建新的BrowserView
   */
  createView(platform: { key: string; url: string; name: string }): void {
    // 如果已存在，先销毁
    if (this.viewPool.has(platform.key)) {
      this.destroyView(platform.key);
    }

    // 创建独立的session
    const ses = session.fromPartition(`persist:${platform.key}`);

    const view = new BrowserView({
      webPreferences: {
        session: ses,
        contextIsolation: true,
        nodeIntegration: false,
      },
    });

    // 添加到主窗口
    this.mainWindow.addBrowserView(view);

    // 加载URL
    view.webContents.loadURL(platform.url);

    // 监听页面标题变化（用于检测登录状态）
    view.webContents.on('page-title-updated', (_event, title) => {
      if (title.includes('登录') || title.includes('login')) {
        this.onLoginExpired(platform.key);
      }
    });

    // 计算初始bounds
    const bounds = this.calculateBounds();

    // 保存到池
    this.viewPool.set(platform.key, {
      view,
      bounds,
      url: platform.url,
    });

    // 设置bounds
    view.setBounds(bounds);

    // 默认隐藏新创建的view
    this.mainWindow.removeBrowserView(view);
  }

  /**
   * 显示指定平台的view
   */
  showView(key: string): void {
    // 隐藏所有view
    this.viewPool.forEach((entry, k) => {
      if (k !== key) {
        try {
          this.mainWindow.removeBrowserView(entry.view);
        } catch (e) {
          // 忽略已经移除的view
        }
      }
    });

    // 显示目标view
    const entry = this.viewPool.get(key);
    if (entry) {
      this.mainWindow.addBrowserView(entry.view);
      entry.view.setBounds(entry.bounds);
      this.currentKey = key;
    }
  }

  /**
   * 销毁指定平台的view
   */
  destroyView(key: string): void {
    const entry = this.viewPool.get(key);
    if (entry) {
      try {
        this.mainWindow.removeBrowserView(entry.view);
        entry.view.webContents.close();
      } catch (e) {
        // 忽略错误
      }
      this.viewPool.delete(key);

      if (this.currentKey === key) {
        this.currentKey = null;
      }
    }
  }

  /**
   * 销毁所有view
   */
  destroyAll(): void {
    this.viewPool.forEach((_, key) => this.destroyView(key));
  }

  /**
   * 获取当前显示的平台key
   */
  getCurrentKey(): string | null {
    return this.currentKey;
  }

  /**
   * 计算BrowserView的bounds
   */
  private calculateBounds(): { x: number; y: number; width: number; height: number } {
    const windowBounds = this.mainWindow.getContentBounds();
    const leftNavWidth = 60; // 左侧导航宽度
    const topBarHeight = 40; // 顶部栏高度

    return {
      x: leftNavWidth,
      y: topBarHeight,
      width: windowBounds.width - leftNavWidth,
      height: windowBounds.height - topBarHeight,
    };
  }

  /**
   * 更新所有view的bounds
   */
  private updateAllBounds(): void {
    const bounds = this.calculateBounds();
    this.viewPool.forEach((entry) => {
      entry.bounds = bounds;
      try {
        entry.view.setBounds(bounds);
      } catch (e) {
        // 忽略错误
      }
    });
  }

  /**
   * 登录过期回调
   */
  private onLoginExpired(key: string): void {
    // 通知渲染进程
    this.mainWindow.webContents.send('python-event', {
      event: 'platform:login_expired',
      data: { platform_key: key },
    });
  }
}
