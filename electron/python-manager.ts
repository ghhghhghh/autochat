/**
 * Python子进程管理器
 * 负责启动、停止、监控Python后端
 */
import { ChildProcess, spawn } from 'child_process';
import * as http from 'http';
import * as path from 'path';
import WebSocket, { WebSocket as WebSocketType } from 'ws';

interface PythonManagerOptions {
  port: number;
  cdpPort: number;
  maxRestartAttempts: number;
}

export class PythonManager {
  private process: ChildProcess | null = null;
  private options: PythonManagerOptions;
  private restartAttempts: number = 0;
  private ws: WebSocketType | null = null;
  private isStarting: boolean = false;

  constructor(options: PythonManagerOptions) {
    this.options = options;
  }

  /**
   * 启动Python后端
   */
  async start(): Promise<void> {
    if (this.isStarting || this.isRunning()) {
      return;
    }

    this.isStarting = true;

    try {
      // 确定Python可执行文件路径
      const pythonPath = this.getPythonPath();

      // 启动参数
      const args = [
        '-m', 'backend.main',
        '--port', String(this.options.port),
        '--cdp-port', String(this.options.cdpPort),
      ];

      // 启动子进程
      this.process = spawn(pythonPath, args, {
        cwd: path.join(__dirname, '..'),
        stdio: ['pipe', 'pipe', 'pipe'],
        env: {
          ...process.env,
          PYTHONUNBUFFERED: '1',
        },
      });

      // 监听输出
      this.process.stdout?.on('data', (data) => {
        console.log(`[Python] ${data.toString().trim()}`);
      });

      this.process.stderr?.on('data', (data) => {
        console.error(`[Python Error] ${data.toString().trim()}`);
      });

      // 监听退出
      this.process.on('exit', (code) => {
        console.log(`Python进程退出，代码: ${code}`);
        this.process = null;
        this.isStarting = false;

        // 自动重启
        if (this.restartAttempts < this.options.maxRestartAttempts) {
          this.restartAttempts++;
          console.log(`尝试重启 (${this.restartAttempts}/${this.options.maxRestartAttempts})...`);
          setTimeout(() => this.start(), 2000);
        }
      });

      // 等待服务就绪
      await this.waitForReady();

      // 连接WebSocket
      this.connectWebSocket();

      this.restartAttempts = 0;
      this.isStarting = false;
      console.log('Python后端启动成功');
    } catch (error) {
      this.isStarting = false;
      throw error;
    }
  }

  /**
   * 停止Python后端
   */
  async stop(): Promise<void> {
    // 关闭WebSocket
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }

    // 关闭进程
    const proc = this.process;
    if (proc) {
      return new Promise((resolve) => {
        proc.on('exit', () => {
          this.process = null;
          resolve();
        });

        // 尝试优雅关闭
        proc.kill('SIGTERM');

        // 5秒后强制关闭
        setTimeout(() => {
          if (this.process) {
            this.process.kill('SIGKILL');
          }
        }, 5000);
      });
    }
  }

  /**
   * 重启Python后端
   */
  async restart(): Promise<void> {
    await this.stop();
    this.restartAttempts = 0;
    await this.start();
  }

  /**
   * 检查是否正在运行
   */
  isRunning(): boolean {
    return this.process !== null && !this.process.killed;
  }

  /**
   * 获取进程PID
   */
  getPid(): number | undefined {
    return this.process?.pid;
  }

  /**
   * 发送HTTP请求到Python后端
   */
  async fetch(endpoint: string, options: any = {}): Promise<any> {
    const url = `http://127.0.0.1:${this.options.port}${endpoint}`;

    return new Promise((resolve, reject) => {
      const req = http.request(url, {
        method: options.method || 'GET',
        headers: {
          'Content-Type': 'application/json',
          ...options.headers,
        },
      }, (res) => {
        let data = '';
        res.on('data', (chunk) => data += chunk);
        res.on('end', () => {
          try {
            resolve(JSON.parse(data));
          } catch (e) {
            resolve(data);
          }
        });
      });

      req.on('error', reject);

      if (options.body) {
        req.write(JSON.stringify(options.body));
      }

      req.end();
    });
  }

  /**
   * 发送POST请求
   */
  async post(endpoint: string, body: any): Promise<any> {
    return this.fetch(endpoint, { method: 'POST', body });
  }

  /**
   * 发送WebSocket事件
   */
  sendWebSocketEvent(event: string, data: any): void {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({ event, data }));
    }
  }

  /**
   * 获取Python可执行文件路径
   */
  private getPythonPath(): string {
    // 开发环境使用系统Python
    if (process.env.NODE_ENV === 'development') {
      return 'python';
    }

    // 生产环境使用打包的Python
    if (process.platform === 'win32') {
      return path.join(process.resourcesPath, 'backend.exe');
    }
    return path.join(process.resourcesPath, 'backend');
  }

  /**
   * 等待服务就绪
   */
  private waitForReady(timeout: number = 30000): Promise<void> {
    const startTime = Date.now();

    return new Promise((resolve, reject) => {
      const check = async () => {
        try {
          await this.fetch('/health');
          resolve();
        } catch (e) {
          if (Date.now() - startTime > timeout) {
            reject(new Error('Python后端启动超时'));
          } else {
            setTimeout(check, 500);
          }
        }
      };

      check();
    });
  }

  /**
   * 连接WebSocket
   */
  private connectWebSocket(): void {
    const wsUrl = `ws://127.0.0.1:${this.options.port}/ws`;

    this.ws = new WebSocket(wsUrl);

    this.ws.on('open', () => {
      console.log('WebSocket连接已建立');
    });

    this.ws.on('message', (data: WebSocket.Data) => {
      try {
        const message = JSON.parse(data.toString());
        // 转发事件到渲染进程
        const { BrowserWindow } = require('electron');
        const mainWindow = BrowserWindow.getAllWindows()[0];
        if (mainWindow) {
          mainWindow.webContents.send('python-event', message);
        }
      } catch (e) {
        console.error('WebSocket消息解析失败:', e);
      }
    });

    this.ws.on('close', () => {
      console.log('WebSocket连接已关闭');
      this.ws = null;
    });

    this.ws.on('error', (error: Error) => {
      console.error('WebSocket错误:', error);
    });
  }
}
