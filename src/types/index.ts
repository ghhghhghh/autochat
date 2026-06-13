/**
 * TypeScript类型定义
 */

/**
 * 平台
 */
export interface Platform {
  id: number;
  name: string;
  key: string;
  url: string;
  icon?: string;
  is_active: boolean;
  created_at?: string;
}

/**
 * 大模型配置
 */
export interface LLMModel {
  id: number;
  display_name: string;
  provider: string;
  base_url?: string;
  model_name: string;
  temperature: number;
  max_tokens: number;
  is_default: boolean;
  created_at?: string;
}

/**
 * 脚本
 */
export interface Script {
  id: number;
  platform_key: string;
  filename: string;
  original_name: string;
  description?: string;
  is_active: boolean;
  created_at?: string;
}

/**
 * 通用响应
 */
export interface ApiResponse<T = any> {
  code: number;
  message: string;
  data?: T;
}

/**
 * Agent对话请求
 */
export interface AgentChatRequest {
  message: string;
  customer_name: string;
  conversation_id?: string;
}

/**
 * Agent对话响应
 */
export interface AgentChatResponse {
  reply: string;
  confidence: number;
  auto_send: boolean;
  conversation_id?: string;
}

/**
 * WebSocket事件
 */
export interface WsEvent {
  event: string;
  data: any;
}

/**
 * Electron API类型声明
 */
export interface ElectronAPI {
  getAppVersion: () => Promise<string>
  getPlatform: () => Promise<string>
  checkBackendStatus: () => Promise<{ isRunning: boolean }>
  restartBackend: () => Promise<{ success: boolean; message: string }>
  switchPlatform: (key: string, url: string) => Promise<{ success: boolean }>
  hideBrowserViews: () => Promise<{ success: boolean }>
  getCurrentPlatform: () => Promise<{ key: string | null }>
  goBack: () => Promise<{ success: boolean }>
  goForward: () => Promise<{ success: boolean }>
  refreshPage: () => Promise<{ success: boolean }>
  navigateTo: (url: string) => Promise<{ success: boolean }>
  getNavigationState: () => Promise<{
    url: string
    canGoBack: boolean
    canGoForward: boolean
  }>
  onPythonEvent: (callback: (event: any, data: WsEvent) => void) => () => void
  sendCaptchaInput: (scriptId: number, input: string) => void
  notifyLoginExpired: (platformKey: string) => void
}

declare global {
  interface Window {
    electronAPI: ElectronAPI
  }
}
