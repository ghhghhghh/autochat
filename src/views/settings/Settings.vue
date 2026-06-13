<template>
  <div class="page-container">
    <h2>设置</h2>

    <el-tabs v-model="activeTab" class="settings-tabs">
      <!-- 大模型配置 -->
      <el-tab-pane label="大模型配置" name="models">
        <ModelList />
      </el-tab-pane>

      <!-- 常规设置 -->
      <el-tab-pane label="常规设置" name="general">
        <GeneralSettings />
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import ModelList from './components/ModelList.vue';
import GeneralSettings from './components/GeneralSettings.vue';

const activeTab = ref('models');
</script>

<style scoped>
.settings-tabs {
  margin-top: 16px;
}
</style>
