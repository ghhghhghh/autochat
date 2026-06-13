<template>
  <div class="model-list">
    <div class="card-header">
      <span>模型列表</span>
      <el-button type="primary" size="small" :icon="Plus" @click="showAddDialog">
        添加模型
      </el-button>
    </div>

    <el-table :data="models" v-loading="loading" stripe>
      <el-table-column prop="display_name" label="名称" width="150" />
      <el-table-column prop="provider" label="提供商" width="100" />
      <el-table-column prop="model_name" label="模型" width="150" />
      <el-table-column label="默认" width="80">
        <template #default="{ row }">
          <el-tag v-if="row.is_default" type="success" size="small">默认</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="temperature" label="温度" width="80" />
      <el-table-column prop="max_tokens" label="最大Token" width="100" />
      <el-table-column label="操作" width="300" fixed="right">
        <template #default="{ row }">
          <div class="table-actions">
            <el-button size="small" @click="showEditDialog(row)">编辑</el-button>
            <el-button
              size="small"
              type="warning"
              :loading="testingId === row.id"
              @click="handleTest(row)"
            >
              测试
            </el-button>
            <el-button
              v-if="!row.is_default"
              size="small"
              type="success"
              @click="handleSetDefault(row)"
            >
              设为默认
            </el-button>
            <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
          </div>
        </template>
      </el-table-column>
    </el-table>

    <!-- 添加/编辑对话框 -->
    <ModelDialog
      v-model="dialogVisible"
      :model="editingModel"
      @success="handleDialogSuccess"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessageBox, ElMessage } from 'element-plus'
import { useModelStore } from '../../../stores/model'
import { testSavedModelConnection } from '../../../api/model'
import type { LLMModel } from '../../../types'
import ModelDialog from './ModelDialog.vue'

const modelStore = useModelStore()

const loading = computed(() => modelStore.loading)
const models = computed(() => modelStore.models)

const dialogVisible = ref(false)
const editingModel = ref<LLMModel | null>(null)
const testingId = ref<number | null>(null)

onMounted(async () => {
  await modelStore.fetchModels()
})

function showAddDialog() {
  editingModel.value = null
  dialogVisible.value = true
}

function showEditDialog(model: LLMModel) {
  editingModel.value = { ...model }
  dialogVisible.value = true
}

async function handleTest(model: LLMModel) {
  testingId.value = model.id
  try {
    const result = await testSavedModelConnection(model.id)

    if (result.success) {
      ElMessage.success(`${model.display_name} 连接测试成功`)
    } else {
      ElMessage.error(`${model.display_name} 连接测试失败: ${result.message}`)
    }
  } catch (error: any) {
    ElMessage.error(`测试失败: ${error.message || '未知错误'}`)
  } finally {
    testingId.value = null
  }
}

async function handleSetDefault(model: LLMModel) {
  try {
    await modelStore.setDefaultModel(model.id)
    ElMessage.success('已设置为默认模型')
  } catch (error) {
    console.error('设置默认模型失败:', error)
  }
}

async function handleDelete(model: LLMModel) {
  try {
    await ElMessageBox.confirm(
      `确定要删除模型 "${model.display_name}" 吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )

    await modelStore.deleteModel(model.id)
    ElMessage.success('删除成功')
  } catch {
    // 用户取消
  }
}

async function handleDialogSuccess() {
  dialogVisible.value = false
  await modelStore.fetchModels()
}
</script>
