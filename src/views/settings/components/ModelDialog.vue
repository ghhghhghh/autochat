<template>
  <el-dialog
    v-model="visible"
    :title="isEdit ? '编辑模型' : '添加模型'"
    width="550px"
    @close="handleClose"
  >
    <el-form
      ref="formRef"
      :model="form"
      :rules="rules"
      label-width="110px"
    >
      <el-form-item label="显示名称" prop="display_name">
        <el-input v-model="form.display_name" placeholder="请输入显示名称" />
      </el-form-item>

      <el-form-item label="提供商" prop="provider">
        <el-select v-model="form.provider" placeholder="请选择提供商">
          <el-option label="OpenAI" value="openai" />
          <el-option label="Claude" value="claude" />
          <el-option label="本地模型" value="local" />
        </el-select>
      </el-form-item>

      <el-form-item label="API密钥" prop="api_key">
        <el-input
          v-model="form.api_key"
          type="password"
          show-password
          placeholder="请输入API密钥"
        />
      </el-form-item>

      <el-form-item label="API地址" prop="base_url">
        <el-input v-model="form.base_url" placeholder="可选，留空使用默认地址" />
      </el-form-item>

      <el-form-item label="模型名称" prop="model_name">
        <el-input v-model="form.model_name" placeholder="如 gpt-4o, claude-3-opus" />
      </el-form-item>

      <el-form-item label="温度">
        <el-slider v-model="form.temperature" :min="0" :max="2" :step="0.1" show-input />
      </el-form-item>

      <el-form-item label="最大Token">
        <el-input-number v-model="form.max_tokens" :min="1" :max="128000" :step="100" />
      </el-form-item>

      <el-form-item label="设为默认">
        <el-switch v-model="form.is_default" />
      </el-form-item>
    </el-form>

    <template #footer>
      <el-button @click="visible = false">取消</el-button>
      <el-button :loading="testing" @click="handleTest">
        测试
      </el-button>
      <el-button type="primary" :loading="submitting" @click="handleSubmit">
        确定
      </el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, reactive, watch, computed } from 'vue'
import type { FormInstance, FormRules } from 'element-plus'
import { ElMessage } from 'element-plus'
import { useModelStore } from '../../../stores/model'
import { testModelConnection } from '../../../api/model'
import type { LLMModel } from '../../../types'

const props = defineProps<{
  modelValue: boolean
  model?: LLMModel | null
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', value: boolean): void
  (e: 'success'): void
}>()

const modelStore = useModelStore()
const formRef = ref<FormInstance>()
const submitting = ref(false)
const testing = ref(false)

const visible = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val),
})

const isEdit = computed(() => !!props.model)

const form = reactive({
  display_name: '',
  provider: 'openai',
  api_key: '',
  base_url: '',
  model_name: '',
  temperature: 0.7,
  max_tokens: 2000,
  is_default: false,
})

const rules: FormRules = {
  display_name: [
    { required: true, message: '请输入显示名称', trigger: 'blur' },
  ],
  provider: [
    { required: true, message: '请选择提供商', trigger: 'change' },
  ],
  api_key: [
    { required: true, message: '请输入API密钥', trigger: 'blur' },
  ],
  model_name: [
    { required: true, message: '请输入模型名称', trigger: 'blur' },
  ],
}

// 监听模型数据变化
watch(
  () => props.model,
  async (val) => {
    if (val) {
      form.display_name = val.display_name
      form.provider = val.provider
      form.base_url = val.base_url || ''
      form.model_name = val.model_name
      form.temperature = val.temperature
      form.max_tokens = val.max_tokens
      form.is_default = val.is_default

      // 编辑时获取完整信息（包含密钥）
      if (val.id) {
        try {
          const { getModelById } = await import('../../../api/model')
          const fullModel = await getModelById(val.id)
          form.api_key = fullModel.api_key || ''
        } catch (error) {
          console.error('获取模型详情失败:', error)
          form.api_key = ''
        }
      }
    } else {
      resetForm()
    }
  },
  { immediate: true }
)

function resetForm() {
  form.display_name = ''
  form.provider = 'openai'
  form.api_key = ''
  form.base_url = ''
  form.model_name = ''
  form.temperature = 0.7
  form.max_tokens = 2000
  form.is_default = false
}

function handleClose() {
  resetForm()
  formRef.value?.resetFields()
}

async function handleTest() {
  // 验证必填字段
  if (!form.provider || !form.api_key || !form.model_name) {
    ElMessage.warning('请先填写提供商、API密钥和模型名称')
    return
  }

  testing.value = true
  try {
    const result = await testModelConnection({
      provider: form.provider,
      api_key: form.api_key,
      base_url: form.base_url || undefined,
      model_name: form.model_name,
    })

    if (result.success) {
      ElMessage.success('连接测试成功')
    } else {
      ElMessage.error(`连接测试失败: ${result.message}`)
    }
  } catch (error: any) {
    ElMessage.error(`测试失败: ${error.message || '未知错误'}`)
  } finally {
    testing.value = false
  }
}

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    await modelStore.createModel({
      display_name: form.display_name,
      provider: form.provider,
      api_key: form.api_key,
      base_url: form.base_url || undefined,
      model_name: form.model_name,
      temperature: form.temperature,
      max_tokens: form.max_tokens,
      is_default: form.is_default,
    })
    ElMessage.success(isEdit.value ? '更新成功' : '添加成功')
    emit('success')
  } catch (error) {
    console.error('提交失败:', error)
  } finally {
    submitting.value = false
  }
}
</script>
