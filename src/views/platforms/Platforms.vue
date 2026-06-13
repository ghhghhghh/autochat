<template>
  <div class="page-container">
    <!-- 页面标题 -->
    <div class="card-header">
      <h2>平台管理</h2>
      <el-button type="primary" :icon="Plus" @click="showAddDialog">
        添加平台
      </el-button>
    </div>

    <!-- 平台列表 -->
    <el-table :data="platforms" v-loading="loading" stripe>
      <el-table-column prop="name" label="平台名称" width="150" />
      <el-table-column prop="key" label="标识" width="120" />
      <el-table-column prop="url" label="URL" min-width="200" show-overflow-tooltip />
      <el-table-column label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'info'">
            {{ row.is_active ? '启用' : '禁用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <div class="table-actions">
            <el-button size="small" @click="showEditDialog(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
          </div>
        </template>
      </el-table-column>
    </el-table>

    <!-- 添加/编辑对话框 -->
    <PlatformDialog
      v-model="dialogVisible"
      :platform="editingPlatform"
      @success="handleDialogSuccess"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue';
import { Plus } from '@element-plus/icons-vue';
import { ElMessageBox, ElMessage } from 'element-plus';
import { usePlatformStore } from '../../stores/platform';
import type { Platform } from '../../types';
import PlatformDialog from './components/PlatformDialog.vue';

const platformStore = usePlatformStore();

const loading = computed(() => platformStore.loading);
const platforms = computed(() => platformStore.platforms);

const dialogVisible = ref(false);
const editingPlatform = ref<Platform | null>(null);

function showAddDialog() {
  editingPlatform.value = null;
  dialogVisible.value = true;
}

function showEditDialog(platform: Platform) {
  editingPlatform.value = { ...platform };
  dialogVisible.value = true;
}

async function handleDelete(platform: Platform) {
  try {
    await ElMessageBox.confirm(
      `确定要删除平台 "${platform.name}" 吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    );

    await platformStore.deletePlatform(platform.key);
    ElMessage.success('删除成功');
  } catch {
    // 用户取消
  }
}

async function handleDialogSuccess() {
  dialogVisible.value = false;
  await platformStore.fetchPlatforms();
}
</script>
