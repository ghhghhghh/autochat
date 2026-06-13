/**
 * 平台状态管理
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { Platform } from '../types'
import * as platformApi from '../api/platform'

export const usePlatformStore = defineStore('platform', () => {
  // 状态
  const platforms = ref<Platform[]>([])
  const currentPlatformKey = ref<string | null>(null)
  const loading = ref(false)

  // 计算属性
  const currentPlatform = computed(() => {
    return platforms.value.find((p) => p.key === currentPlatformKey.value) || null
  })

  const activePlatforms = computed(() => {
    return platforms.value.filter((p) => p.is_active)
  })

  /**
   * 获取所有平台
   */
  async function fetchPlatforms() {
    loading.value = true
    try {
      platforms.value = await platformApi.getPlatforms()
    } catch (error) {
      console.error('获取平台列表失败:', error)
    } finally {
      loading.value = false
    }
  }

  /**
   * 设置当前平台
   */
  async function setCurrentPlatform(key: string) {
    currentPlatformKey.value = key

    // 获取平台信息
    const platform = platforms.value.find((p) => p.key === key)

    // 通知Electron切换BrowserView
    if (window.electronAPI && platform) {
      await window.electronAPI.switchPlatform(key, platform.url)
    }
  }

  /**
   * 隐藏BrowserView（显示设置/脚本管理页面时）
   */
  async function hideBrowserViews() {
    if (window.electronAPI) {
      await window.electronAPI.hideBrowserViews()
    }
    currentPlatformKey.value = null
  }

  /**
   * 创建平台
   */
  async function createPlatform(data: {
    name: string
    key: string
    url: string
    icon?: string
  }) {
    await platformApi.createOrUpdatePlatform(data)
    await fetchPlatforms()
  }

  /**
   * 更新平台
   */
  async function updatePlatform(key: string, data: Partial<Platform>) {
    await platformApi.updatePlatform(key, data)
    await fetchPlatforms()
  }

  /**
   * 删除平台
   */
  async function deletePlatform(key: string) {
    await platformApi.deletePlatform(key)
    if (currentPlatformKey.value === key) {
      currentPlatformKey.value = null
    }
    await fetchPlatforms()
  }

  return {
    platforms,
    currentPlatformKey,
    currentPlatform,
    activePlatforms,
    loading,
    fetchPlatforms,
    setCurrentPlatform,
    hideBrowserViews,
    createPlatform,
    updatePlatform,
    deletePlatform,
  }
})
