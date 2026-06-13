<template>
  <div class="main-layout">
    <!-- 顶部栏 -->
    <TopBar />

    <div class="layout-body">
      <!-- 左侧导航 -->
      <LeftNav />

      <!-- 右侧内容区 -->
      <div class="content-area">
        <!-- 浏览器导航工具栏 -->
        <BrowserToolbar />

        <!-- 当选择平台时，显示BrowserView占位区域 -->
        <div v-if="currentPlatformKey" class="browser-view-placeholder">
          <div class="placeholder-text">
            <el-icon :size="48"><Monitor /></el-icon>
            <p>{{ currentPlatform?.name || '加载中...' }}</p>
          </div>
        </div>
        <!-- 当选择设置/脚本管理页面时，显示路由内容 -->
        <router-view v-else />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Monitor } from '@element-plus/icons-vue'
import TopBar from './TopBar.vue'
import LeftNav from './LeftNav.vue'
import BrowserToolbar from './BrowserToolbar.vue'
import { usePlatformStore } from '../stores/platform'
import { useWebSocket } from '../hooks/useWebSocket'

const platformStore = usePlatformStore()

const currentPlatformKey = computed(() => platformStore.currentPlatformKey)
const currentPlatform = computed(() => platformStore.currentPlatform)

// 初始化WebSocket监听
useWebSocket()
</script>

<style scoped lang="scss">
.main-layout {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background-color: #f5f7fa;
}

.layout-body {
  display: flex;
  flex: 1;
  overflow: hidden;
}

.content-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background-color: #ffffff;
  position: relative;
}

.browser-view-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  flex: 1;
  background-color: #f5f7fa;
}

.placeholder-text {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  color: #909399;

  p {
    margin: 0;
    font-size: 16px;
  }
}
</style>
