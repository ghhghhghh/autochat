<template>
  <div class="page-container">
    <!-- 页面标题 -->
    <div class="card-header">
      <h2>脚本管理</h2>
      <el-button type="primary" :icon="Upload" @click="showUploadDialog">
        上传脚本
      </el-button>
    </div>

    <!-- 平台筛选 -->
    <div class="filter-bar">
      <el-select v-model="selectedPlatform" placeholder="选择平台" clearable>
        <el-option
          v-for="platform in platforms"
          :key="platform.key"
          :label="platform.name"
          :value="platform.key"
        />
      </el-select>
    </div>

    <!-- 脚本列表 -->
    <el-table :data="filteredScripts" v-loading="loading" stripe>
      <el-table-column prop="original_name" label="文件名" width="200" />
      <el-table-column prop="platform_key" label="平台" width="120" />
      <el-table-column prop="description" label="描述" min-width="200" show-overflow-tooltip />
      <el-table-column label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'info'" size="small">
            {{ row.is_active ? '启用' : '禁用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="上传时间" width="180" />
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <div class="table-actions">
            <el-button size="small" type="primary" @click="handleRun(row)">
              运行
            </el-button>
            <el-button size="small" type="danger" @click="handleDelete(row)">
              删除
            </el-button>
          </div>
        </template>
      </el-table-column>
    </el-table>

    <!-- 上传对话框 -->
    <ScriptUpload
      v-model="uploadDialogVisible"
      :platforms="platforms"
      @success="handleUploadSuccess"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue';
import { Upload } from '@element-plus/icons-vue';
import { ElMessageBox, ElMessage } from 'element-plus';
import { usePlatformStore } from '../../stores/platform';
import * as scriptApi from '../../api/script';
import type { Script, Platform } from '../../types';
import ScriptUpload from './components/ScriptUpload.vue';

const platformStore = usePlatformStore();

const scripts = ref<Script[]>([]);
const loading = ref(false);
const selectedPlatform = ref('');
const uploadDialogVisible = ref(false);

const platforms = computed(() => platformStore.platforms);

const filteredScripts = computed(() => {
  if (!selectedPlatform.value) {
    return scripts.value;
  }
  return scripts.value.filter((s) => s.platform_key === selectedPlatform.value);
});

onMounted(async () => {
  await fetchScripts();
});

async function fetchScripts() {
  loading.value = true;
  try {
    scripts.value = await scriptApi.getScripts();
  } catch (error) {
    console.error('获取脚本列表失败:', error);
  } finally {
    loading.value = false;
  }
}

function showUploadDialog() {
  uploadDialogVisible.value = true;
}

async function handleRun(script: Script) {
  try {
    await scriptApi.runScript(script.id, script.platform_key);
    ElMessage.success('脚本已开始运行');
  } catch (error) {
    console.error('运行脚本失败:', error);
  }
}

async function handleDelete(script: Script) {
  try {
    await ElMessageBox.confirm(
      `确定要删除脚本 "${script.original_name}" 吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    );

    await scriptApi.deleteScript(script.id);
    ElMessage.success('删除成功');
    await fetchScripts();
  } catch {
    // 用户取消
  }
}

async function handleUploadSuccess() {
  uploadDialogVisible.value = false;
  await fetchScripts();
}
</script>

<style scoped>
.filter-bar {
  margin-bottom: 16px;
}
</style>
