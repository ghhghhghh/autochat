<template>
  <div class="browser-toolbar" v-if="currentPlatformKey">
    <!-- 导航按钮 -->
    <div class="nav-buttons">
      <el-button :icon="Back" size="small" @click="handleBack" :disabled="!canGoBack" />
      <el-button :icon="Right" size="small" @click="handleForward" :disabled="!canGoForward" />
      <el-button :icon="Refresh" size="small" @click="handleRefresh" />
    </div>

    <!-- 地址栏 -->
    <div class="address-bar">
      <el-input
        v-model="currentUrl"
        placeholder="输入网址..."
        size="small"
        @keyup.enter="handleNavigate"
      >
        <template #prefix>
          <el-icon><Link /></el-icon>
        </template>
      </el-input>
    </div>

    <!-- 自动回复控制 -->
    <div class="auto-reply-control">
      <el-button
        :type="autoReplyRunning ? 'danger' : 'success'"
        size="small"
        :loading="autoReplyLoading"
        @click="toggleAutoReply"
      >
        {{ autoReplyRunning ? '停止自动回复' : '启动自动回复' }}
      </el-button>
    </div>

    <!-- 当前平台名称 -->
    <div class="platform-name">
      <el-tag type="primary" size="small">{{ currentPlatform?.name }}</el-tag>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { Back, Right, Refresh, Link } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { usePlatformStore } from '../stores/platform'
import { startAutoReply, stopAutoReply, getAgentStatus } from '../api/agent'

const platformStore = usePlatformStore()

const currentPlatformKey = computed(() => platformStore.currentPlatformKey)
const currentPlatform = computed(() => platformStore.currentPlatform)

const currentUrl = ref('')
const canGoBack = ref(false)
const canGoForward = ref(false)
const autoReplyRunning = ref(false)
const autoReplyLoading = ref(false)

// 监听平台切换，更新URL
watch(currentPlatformKey, async (key) => {
  if (key) {
    const platform = platformStore.platforms.find(p => p.key === key)
    if (platform) {
      currentUrl.value = platform.url
    }
    // 获取导航状态
    await updateNavigationState()
    // 检查自动回复状态
    await checkAutoReplyStatus()
  }
})

// 更新导航状态
async function updateNavigationState() {
  if (window.electronAPI) {
    try {
      const state = await window.electronAPI.getNavigationState()
      canGoBack.value = state.canGoBack
      canGoForward.value = state.canGoForward
      if (state.url) {
        currentUrl.value = state.url
      }
    } catch (e) {
      // 忽略
    }
  }
}

// 检查自动回复状态
async function checkAutoReplyStatus() {
  if (!currentPlatformKey.value) return

  try {
    const status = await getAgentStatus(currentPlatformKey.value)
    autoReplyRunning.value = status.running
  } catch (e) {
    // 忽略
  }
}

// 监听URL变化事件
let urlCheckInterval: any = null

onMounted(async () => {
  // 定期检查URL变化
  urlCheckInterval = setInterval(updateNavigationState, 1000)
  // 检查自动回复状态
  await checkAutoReplyStatus()
})

onUnmounted(() => {
  if (urlCheckInterval) {
    clearInterval(urlCheckInterval)
  }
})

// 切换自动回复
async function toggleAutoReply() {
  if (!currentPlatformKey.value) return

  autoReplyLoading.value = true
  try {
    if (autoReplyRunning.value) {
      const result = await stopAutoReply(currentPlatformKey.value)
      if (result.code === 0) {
        autoReplyRunning.value = false
        ElMessage.success('已停止自动回复')
      } else {
        ElMessage.warning(result.message || '停止失败')
      }
    } else {
      const result = await startAutoReply(currentPlatformKey.value)
      if (result.code === 0) {
        autoReplyRunning.value = true
        ElMessage.success('已启动自动回复')
      } else {
        ElMessage.warning(result.message || '启动失败')
      }
    }
  } catch (error: any) {
    const message = error.response?.data?.message || error.message || '操作失败'
    ElMessage.error(message)
  } finally {
    autoReplyLoading.value = false
  }
}

// 后退
async function handleBack() {
  if (window.electronAPI) {
    await window.electronAPI.goBack()
    setTimeout(updateNavigationState, 500)
  }
}

// 前进
async function handleForward() {
  if (window.electronAPI) {
    await window.electronAPI.goForward()
    setTimeout(updateNavigationState, 500)
  }
}

// 刷新
async function handleRefresh() {
  if (window.electronAPI) {
    await window.electronAPI.refreshPage()
    setTimeout(updateNavigationState, 500)
  }
}

// 导航到新地址
async function handleNavigate() {
  if (!currentUrl.value) return

  // 如果没有http前缀，添加https://
  let url = currentUrl.value
  if (!url.startsWith('http://') && !url.startsWith('https://')) {
    url = 'https://' + url
    currentUrl.value = url
  }

  if (window.electronAPI) {
    await window.electronAPI.navigateTo(url)
    setTimeout(updateNavigationState, 500)
  }
}
</script>

<style scoped lang="scss">
.browser-toolbar {
  display: flex;
  align-items: center;
  gap: 8px;
  height: 40px;
  padding: 0 12px;
  background-color: #ffffff;
  border-bottom: 1px solid #e4e7ed;
}

.nav-buttons {
  display: flex;
  gap: 4px;

  .el-button {
    padding: 6px;
  }
}

.address-bar {
  flex: 1;

  :deep(.el-input__wrapper) {
    border-radius: 16px;
    background-color: #f5f7fa;
  }
}

.auto-reply-control {
  margin-left: 8px;
}

.platform-name {
  margin-left: 8px;
}
</style>
