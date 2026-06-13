/**
 * 平台API
 */
import apiClient from './index';
import type { ApiResponse, Platform } from '../types';

/**
 * 获取所有平台
 */
export async function getPlatforms(): Promise<Platform[]> {
  const response = await apiClient.get<ApiResponse<{ platforms: Platform[] }>>('/platforms');
  return response.data.data?.platforms || [];
}

/**
 * 获取单个平台
 */
export async function getPlatformByKey(key: string): Promise<Platform> {
  const response = await apiClient.get<ApiResponse<Platform>>(`/platforms/${key}`);
  return response.data.data!;
}

/**
 * 创建/更新平台
 */
export async function createOrUpdatePlatform(data: {
  name: string;
  key: string;
  url: string;
  icon?: string;
  is_active?: boolean;
}): Promise<Platform> {
  const response = await apiClient.post<ApiResponse<Platform>>('/platforms', data);
  return response.data.data!;
}

/**
 * 更新平台
 */
export async function updatePlatform(
  key: string,
  data: Partial<Platform>
): Promise<Platform> {
  const response = await apiClient.put<ApiResponse<Platform>>(`/platforms/${key}`, data);
  return response.data.data!;
}

/**
 * 删除平台
 */
export async function deletePlatform(key: string): Promise<void> {
  await apiClient.delete(`/platforms/${key}`);
}
