<template>
  <el-dialog
    v-model="visible"
    title="上传脚本"
    width="500px"
    @close="handleClose"
  >
    <el-form
      ref="formRef"
      :model="form"
      :rules="rules"
      label-width="100px"
    >
      <el-form-item label="选择平台" prop="platform_key">
        <el-select v-model="form.platform_key" placeholder="请选择平台">
          <el-option
            v-for="platform in platforms"
            :key="platform.key"
            :label="platform.name"
            :value="platform.key"
          />
        </el-select>
      </el-form-item>

      <el-form-item label="脚本文件" prop="file">
        <el-upload
          ref="uploadRef"
          :auto-upload="false"
          :limit="1"
          accept=".py"
          :on-change="handleFileChange"
          :on-remove="handleFileRemove"
        >
          <el-button type="primary">选择文件</el-button>
          <template #tip>
            <div class="el-upload__tip">只能上传 .py 文件</div>
          </template>
        </el-upload>
      </el-form-item>

      <el-form-item label="描述">
        <el-input
          v-model="form.description"
          type="textarea"
          :rows="3"
          placeholder="脚本描述（可选）"
        />
      </el-form-item>
    </el-form>

    <template #footer>
      <el-button @click="visible = false">取消</el-button>
      <el-button type="primary" :loading="submitting" @click="handleSubmit">
        上传
      </el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue';
import type { FormInstance, FormRules, UploadFile } from 'element-plus';
import { ElMessage } from 'element-plus';
import * as scriptApi from '../../../api/script';
import type { Platform } from '../../../types';

const props = defineProps<{
  modelValue: boolean;
  platforms: Platform[];
}>();

const emit = defineEmits<{
  (e: 'update:modelValue', value: boolean): void;
  (e: 'success'): void;
}>();

const formRef = ref<FormInstance>();
const uploadRef = ref();
const submitting = ref(false);

const visible = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val),
});

const form = reactive({
  platform_key: '',
  description: '',
  file: null as File | null,
});

const rules: FormRules = {
  platform_key: [
    { required: true, message: '请选择平台', trigger: 'change' },
  ],
  file: [
    { required: true, message: '请选择脚本文件', trigger: 'change' },
  ],
};

function handleFileChange(uploadFile: UploadFile) {
  form.file = uploadFile.raw || null;
}

function handleFileRemove() {
  form.file = null;
}

function handleClose() {
  form.platform_key = '';
  form.description = '';
  form.file = null;
  formRef.value?.resetFields();
}

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false);
  if (!valid) return;

  if (!form.file) {
    ElMessage.error('请选择脚本文件');
    return;
  }

  submitting.value = true;
  try {
    await scriptApi.uploadScript(form.file, form.platform_key, form.description);
    ElMessage.success('上传成功');
    emit('success');
  } catch (error) {
    console.error('上传失败:', error);
  } finally {
    submitting.value = false;
  }
}
</script>
