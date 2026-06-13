<template>
  <div class="general-settings">
    <el-form label-width="150px">
      <!-- 自动发送 -->
      <el-form-item label="自动发送回复">
        <el-switch v-model="autoSend" />
        <span class="form-tip">
          开启后，高置信度的AI回复将自动发送
        </span>
      </el-form-item>

      <!-- 置信度阈值 -->
      <el-form-item label="置信度阈值">
        <el-slider
          v-model="confidenceThreshold"
          :min="0"
          :max="1"
          :step="0.05"
          show-input
        />
        <span class="form-tip">
          低于此阈值的回复需要人工确认
        </span>
      </el-form-item>

      <!-- 后端状态 -->
      <el-form-item label="后端状态">
        <div class="backend-status">
          <el-tag :type="backendRunning ? 'success' : 'danger'">
            {{ backendRunning ? '运行中' : '未运行' }}
          </el-tag>
          <el-button
            v-if="!backendRunning"
            type="primary"
            size="small"
            @click="handleRestartBackend"
          >
            重启
          </el-button>
        </div>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { ElMessage } from 'element-plus'
import { useSettingStore } from '../../../stores/setting'

const settingStore = useSettingStore()

const autoSend = computed({
  get: () => settingStore.autoSend,
  set: (val) => settingStore.setAutoSend(val),
})

const confidenceThreshold = computed({
  get: () => settingStore.confidenceThreshold,
  set: (val) => settingStore.setConfidenceThreshold(val),
})

const backendRunning = computed(() => settingStore.backendRunning)

async function handleRestartBackend() {
  const result = await settingStore.restartBackend()
  if (result.success) {
    ElMessage.success(result.message)
  } else {
    ElMessage.error(result.message)
  }
}
</script>

<style scoped>
.general-settings {
  max-width: 600px;
  padding: 20px 0;
}

.form-tip {
  margin-left: 12px;
  font-size: 12px;
  color: #909399;
}

.backend-status {
  display: flex;
  align-items: center;
  gap: 12px;
}
</style>
