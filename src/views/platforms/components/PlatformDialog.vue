<template>
  <el-dialog
    v-model="visible"
    :title="isEdit ? '编辑平台' : '添加平台'"
    width="500px"
    @close="handleClose"
  >
    <el-form
      ref="formRef"
      :model="form"
      :rules="rules"
      label-width="100px"
    >
      <el-form-item label="平台名称" prop="name">
        <el-input v-model="form.name" placeholder="请输入平台名称" />
      </el-form-item>

      <el-form-item label="平台标识" prop="key">
        <el-input
          v-model="form.key"
          placeholder="请输入平台标识（如 taobao）"
          :disabled="isEdit"
        />
      </el-form-item>

      <el-form-item label="平台URL" prop="url">
        <el-input v-model="form.url" placeholder="请输入平台首页URL" />
      </el-form-item>

      <el-form-item label="图标">
        <el-input v-model="form.icon" placeholder="图标base64或URL（可选）" />
      </el-form-item>

      <el-form-item label="启用">
        <el-switch v-model="form.is_active" />
      </el-form-item>
    </el-form>

    <template #footer>
      <el-button @click="visible = false">取消</el-button>
      <el-button type="primary" :loading="submitting" @click="handleSubmit">
        确定
      </el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, reactive, watch, computed } from 'vue';
import type { FormInstance, FormRules } from 'element-plus';
import { ElMessage } from 'element-plus';
import { usePlatformStore } from '../../../stores/platform';
import type { Platform } from '../../../types';

const props = defineProps<{
  modelValue: boolean;
  platform?: Platform | null;
}>();

const emit = defineEmits<{
  (e: 'update:modelValue', value: boolean): void;
  (e: 'success'): void;
}>();

const platformStore = usePlatformStore();
const formRef = ref<FormInstance>();
const submitting = ref(false);

const visible = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val),
});

const isEdit = computed(() => !!props.platform);

const form = reactive({
  name: '',
  key: '',
  url: '',
  icon: '',
  is_active: true,
});

const rules: FormRules = {
  name: [
    { required: true, message: '请输入平台名称', trigger: 'blur' },
    { min: 1, max: 100, message: '长度在 1 到 100 个字符', trigger: 'blur' },
  ],
  key: [
    { required: true, message: '请输入平台标识', trigger: 'blur' },
    { pattern: /^[a-z0-9_]+$/, message: '只能包含小写字母、数字和下划线', trigger: 'blur' },
  ],
  url: [
    { required: true, message: '请输入平台URL', trigger: 'blur' },
    { type: 'url', message: '请输入有效的URL', trigger: 'blur' },
  ],
};

// 监听平台数据变化
watch(
  () => props.platform,
  (val) => {
    if (val) {
      form.name = val.name;
      form.key = val.key;
      form.url = val.url;
      form.icon = val.icon || '';
      form.is_active = val.is_active;
    } else {
      resetForm();
    }
  },
  { immediate: true }
);

function resetForm() {
  form.name = '';
  form.key = '';
  form.url = '';
  form.icon = '';
  form.is_active = true;
}

function handleClose() {
  resetForm();
  formRef.value?.resetFields();
}

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false);
  if (!valid) return;

  submitting.value = true;
  try {
    await platformStore.createPlatform({
      name: form.name,
      key: form.key,
      url: form.url,
      icon: form.icon || undefined,
    });
    ElMessage.success(isEdit.value ? '更新成功' : '添加成功');
    emit('success');
  } catch (error) {
    console.error('提交失败:', error);
  } finally {
    submitting.value = false;
  }
}
</script>
