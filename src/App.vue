<template>
  <el-config-provider :locale="zhCn">
    <MainLayout />
  </el-config-provider>
</template>

<script setup lang="ts">
import { onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
import MainLayout from './components/MainLayout.vue'
import { usePlatformStore } from './stores/platform'

const route = useRoute()
const platformStore = usePlatformStore()

onMounted(async () => {
  // 初始化加载平台数据
  await platformStore.fetchPlatforms()
})

// 监听路由变化，切换到设置/脚本管理页面时隐藏BrowserView
watch(
  () => route.path,
  (path) => {
    if (path === '/settings' || path === '/scripts' || path === '/platforms') {
      platformStore.hideBrowserViews()
    }
  }
)
</script>

<style>
html, body {
  margin: 0;
  padding: 0;
  height: 100%;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
}

#app {
  height: 100%;
}
</style>
