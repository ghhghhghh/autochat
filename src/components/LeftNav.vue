<template>
  <div class="left-nav">
    <!-- 平台列表 -->
    <div class="platform-list">
      <div
        v-for="platform in activePlatforms"
        :key="platform.key"
        class="platform-item"
        :class="{ active: currentPlatformKey === platform.key }"
        @click="handlePlatformClick(platform.key)"
      >
        <el-tooltip :content="platform.name" placement="right">
          <div class="platform-icon-wrapper">
            <el-icon v-if="!platform.icon" :size="24"><Shop /></el-icon>
            <img v-else :src="platform.icon" :alt="platform.name" class="platform-icon" />
          </div>
        </el-tooltip>
      </div>

      <!-- 添加平台按钮 -->
      <div class="platform-item add-btn" @click="handleAddPlatform">
        <el-tooltip content="管理平台" placement="right">
          <el-icon :size="24"><Plus /></el-icon>
        </el-tooltip>
      </div>
    </div>

    <!-- 底部导航 -->
    <div class="bottom-nav">
      <div class="platform-item" @click="goToScripts">
        <el-tooltip content="脚本管理" placement="right">
          <el-icon :size="24"><Document /></el-icon>
        </el-tooltip>
      </div>
      <div class="platform-item" @click="goToSettings">
        <el-tooltip content="设置" placement="right">
          <el-icon :size="24"><Setting /></el-icon>
        </el-tooltip>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue';
import { useRouter } from 'vue-router';
import { Shop, Plus, Document, Setting } from '@element-plus/icons-vue';
import { usePlatformStore } from '../stores/platform';

const router = useRouter();
const platformStore = usePlatformStore();

const activePlatforms = computed(() => platformStore.activePlatforms);
const currentPlatformKey = computed(() => platformStore.currentPlatformKey);

async function handlePlatformClick(key: string) {
  await platformStore.setCurrentPlatform(key);
}

function handleAddPlatform() {
  router.push('/platforms');
}

function goToScripts() {
  router.push('/scripts');
}

function goToSettings() {
  router.push('/settings');
}
</script>

<style scoped lang="scss">
.left-nav {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  width: 60px;
  background-color: #304156;
  border-right: 1px solid #304156;
}

.platform-list,
.bottom-nav {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 8px 0;
}

.platform-item {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 44px;
  height: 44px;
  margin: 4px 0;
  border-radius: 8px;
  cursor: pointer;
  color: #bfcbd9;
  transition: all 0.2s;

  &:hover {
    background-color: #263445;
    color: #ffffff;
  }

  &.active {
    background-color: #409eff;
    color: #ffffff;
  }

  &.add-btn {
    margin-top: 8px;
    border: 1px dashed #bfcbd9;

    &:hover {
      border-color: #ffffff;
    }
  }
}

.platform-icon-wrapper {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
}

.platform-icon {
  width: 24px;
  height: 24px;
  object-fit: contain;
}

.bottom-nav {
  border-top: 1px solid #3d4f5f;
  padding-top: 8px;
}
</style>
