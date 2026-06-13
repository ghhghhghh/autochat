/**
 * 大模型API
 */
import apiClient from './index'
import type { ApiResponse, LLMModel } from '../types'

/**
 * 获取所有模型
 */
export async function getModels(): Promise<LLMModel[]> {
  const response = await apiClient.get<ApiResponse<{ models: LLMModel[] }>>('/models')
  return response.data.data?.models || []
}

/**
 * 获取单个模型（包含密钥）
 */
export async function getModelById(id: number): Promise<LLMModel> {
  const response = await apiClient.get<ApiResponse<LLMModel>>(`/models/${id}?include_key=true`)
  return response.data.data!
}

/**
 * 创建模型
 */
export async function createModel(data: {
  display_name: string
  provider: string
  api_key: string
  base_url?: string
  model_name: string
  temperature?: number
  max_tokens?: number
  is_default?: boolean
}): Promise<{ id: number }> {
  const response = await apiClient.post<ApiResponse<{ id: number }>>('/models', data)
  return response.data.data!
}

/**
 * 更新模型
 */
export async function updateModel(
  id: number,
  data: Partial<{
    display_name: string
    provider: string
    api_key: string
    base_url?: string
    model_name: string
    temperature: number
    max_tokens: number
    is_default: boolean
  }>
): Promise<LLMModel> {
  const response = await apiClient.put<ApiResponse<LLMModel>>(`/models/${id}`, data)
  return response.data.data!
}

/**
 * 删除模型
 */
export async function deleteModel(id: number): Promise<void> {
  await apiClient.delete(`/models/${id}`)
}

/**
 * 设置默认模型
 */
export async function setDefaultModel(id: number): Promise<LLMModel> {
  const response = await apiClient.patch<ApiResponse<LLMModel>>(`/models/${id}/default`)
  return response.data.data!
}

/**
 * 测试模型连接（新配置）
 */
export async function testModelConnection(data: {
  provider: string
  api_key: string
  base_url?: string
  model_name: string
}): Promise<{ success: boolean; message: string }> {
  const response = await apiClient.post<ApiResponse<{ success: boolean; message: string }>>('/models/test', data)
  if (response.data.code === 0) {
    return response.data.data!
  }
  return { success: false, message: response.data.message }
}

/**
 * 测试已保存模型连接
 */
export async function testSavedModelConnection(id: number): Promise<{ success: boolean; message: string }> {
  const response = await apiClient.post<ApiResponse<{ success: boolean; message: string }>>(`/models/${id}/test`)
  if (response.data.code === 0) {
    return response.data.data!
  }
  return { success: false, message: response.data.message }
}
