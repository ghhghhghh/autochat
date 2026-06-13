/**
 * 设置状态管理
 */
import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useSettingStore = defineStore('setting', () => {
  // 状态
  const autoSend = ref(false)
  const confidenceThreshold = ref(0.8)
  const backendRunning = ref(false)

  /**
   * 更新自动发送设置
   */
  function setAutoSend(value: boolean) {
    autoSend.value = value
  }

  /**
   * 更新置信度阈值
   */
  function setConfidenceThreshold(value: number) {
    confidenceThreshold.value = value
  }

  /**
   * 更新后端状态
   */
  function setBackendStatus(running: boolean) {
    backendRunning.value = running
  }

  /**
   * 检查后端状态
   */
  async function checkBackendStatus() {
    if (window.electronAPI) {
      try {
        const status = await window.electronAPI.checkBackendStatus()
        backendRunning.value = status.isRunning
      } catch {
        backendRunning.value = false
      }
    }
  }

  /**
   * 重启后端
   */
  async function restartBackend() {
    if (window.electronAPI) {
      try {
        const result = await window.electronAPI.restartBackend()
        backendRunning.value = result.success
        return result
      } catch (error) {
        return { success: false, message: '重启失败' }
      }
    }
    return { success: false, message: '未在Electron环境中' }
  }

  return {
    autoSend,
    confidenceThreshold,
    backendRunning,
    setAutoSend,
    setConfidenceThreshold,
    setBackendStatus,
    checkBackendStatus,
    restartBackend,
  }
})
