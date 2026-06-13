/**
 * 脚本API
 */
import apiClient from './index';
import type { ApiResponse, Script } from '../types';

/**
 * 获取脚本列表
 */
export async function getScripts(platformKey?: string): Promise<Script[]> {
  const params = platformKey ? { platform_key: platformKey } : {};
  const response = await apiClient.get<ApiResponse<{ scripts: Script[] }>>('/scripts', { params });
  return response.data.data?.scripts || [];
}

/**
 * 获取单个脚本
 */
export async function getScriptById(id: number): Promise<Script> {
  const response = await apiClient.get<ApiResponse<Script>>(`/scripts/${id}`);
  return response.data.data!;
}

/**
 * 上传脚本
 */
export async function uploadScript(
  file: File,
  platformKey: string,
  description?: string
): Promise<Script> {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('platform_key', platformKey);
  if (description) {
    formData.append('description', description);
  }

  const response = await apiClient.post<ApiResponse<Script>>('/scripts/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data.data!;
}

/**
 * 运行脚本
 */
export async function runScript(scriptId: number, platformKey: string): Promise<any> {
  const response = await apiClient.post<ApiResponse>('/scripts/run', {
    script_id: scriptId,
    platform_key: platformKey,
  });
  return response.data.data;
}

/**
 * 删除脚本
 */
export async function deleteScript(id: number): Promise<void> {
  await apiClient.delete(`/scripts/${id}`);
}
