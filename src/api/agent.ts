/**
 * Agent API
 */
import axios from 'axios'
import apiClient from './index'
import type { AgentChatRequest, AgentChatResponse, ApiResponse } from '../types'

// 创建独立的axios实例，不带拦截器
const rawClient = axios.create({
  baseURL: 'http://127.0.0.1:5000/api/v1',
  timeout: 10000,
})

/**
 * 向Agent发送消息
 */
export async function sendAgentMessage(
  platformKey: string,
  data: AgentChatRequest
): Promise<AgentChatResponse> {
  const response = await apiClient.post<ApiResponse<AgentChatResponse>>(
    `/agent/${platformKey}/chat`,
    data
  )
  return response.data.data!
}

/**
 * 启动自动回复
 */
export async function startAutoReply(
  platformKey: string,
  interval: number = 5
): Promise<ApiResponse> {
  const response = await apiClient.post<ApiResponse>(
    `/agent/${platformKey}/start?interval=${interval}`
  )
  return response.data
}

/**
 * 停止自动回复
 */
export async function stopAutoReply(platformKey: string): Promise<ApiResponse> {
  const response = await apiClient.post<ApiResponse>(
    `/agent/${platformKey}/stop`
  )
  return response.data
}

/**
 * 获取Agent服务状态
 */
export async function getAgentStatus(platformKey?: string): Promise<{
  initialized: boolean
  running: boolean
  platform_key: string | null
  platforms: Record<string, boolean>
  message: string
}> {
  const params = platformKey ? `?platform_key=${platformKey}` : ''
  // 使用独立的axios实例，绕过拦截器的code检查
  const response = await rawClient.get(`/agent/status${params}`)
  return response.data
}

/**
 * 获取客户记忆
 */
export async function getCustomerMemory(
  platformKey: string,
  customerName: string
): Promise<any[]> {
  const response = await apiClient.get<ApiResponse<{ memories: any[] }>>(
    `/agent/${platformKey}/memory/${customerName}`
  )
  return response.data.data?.memories || []
}
