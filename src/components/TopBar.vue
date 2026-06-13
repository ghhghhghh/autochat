<template>
  <div class="top-bar">
    <!-- 左侧：应用标题 -->
    <div class="top-bar-left">
      <el-icon class="app-icon"><ChatDotRound /></el-icon>
      <span class="app-title">电商客服自动化</span>
    </div>

    <!-- 中间：当前平台 -->
    <div class="top-bar-center">
      <template v-if="currentPlatform">
        <el-tag type="primary" size="large">
          {{ currentPlatform.name }}
        </el-tag>
      </template>
      <template v-else>
        <span class="no-platform">请选择平台</span>
      </template>
    </div>

    <!-- 右侧：状态和设置 -->
    <div class="top-bar-right">
      <!-- 后端状态 -->
      <el-tooltip :content="backendStatusText" placement="bottom">
        <el-badge :type="backendRunning ? 'success' : 'danger'" is-dot>
          <el-icon class="status-icon"><Connection /></el-icon>
        </el-badge>
      </el-tooltip>

      <!-- 设置按钮 -->
      <el-button :icon="Setting" circle @click="goToSettings" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ChatDotRound, Connection, Setting } from '@element-plus/icons-vue'
import { usePlatformStore } from '../stores/platform'
import { useSettingStore } from '../stores/setting'

const router = useRouter()
const platformStore = usePlatformStore()
const settingStore = useSettingStore()

const currentPlatform = computed(() => platformStore.currentPlatform)
const backendRunning = computed(() => settingStore.backendRunning)

const backendStatusText = computed(() => {
  return backendRunning.value ? '后端运行中' : '后端未运行'
})

onMounted(() => {
  settingStore.checkBackendStatus()
})

function goToSettings() {
  router.push('/settings')
}
</script>

<style scoped lang="scss">
.top-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 48px;
  padding: 0 16px;
  background-color: #ffffff;
  border-bottom: 1px solid #e4e7ed;
  -webkit-app-region: drag;
}

.top-bar-left {
  display: flex;
  align-items: center;
  gap: 8px;

  .app-icon {
    font-size: 24px;
    color: #409eff;
  }

  .app-title {
    font-size: 16px;
    font-weight: 600;
    color: #303133;
  }
}

.top-bar-center {
  -webkit-app-region: no-drag;

  .no-platform {
    color: #909399;
    font-size: 14px;
  }
}

.top-bar-right {
  display: flex;
  align-items: center;
  gap: 12px;
  -webkit-app-region: no-drag;

  .status-icon {
    font-size: 20px;
    cursor: pointer;
    color: #606266;

    &:hover {
      color: #409eff;
    }
  }
}
</style>
