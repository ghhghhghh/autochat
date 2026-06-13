/**
 * 大模型状态管理
 */
import { defineStore } from 'pinia';
import { ref, computed } from 'vue';
import type { LLMModel } from '../types';
import * as modelApi from '../api/model';

export const useModelStore = defineStore('model', () => {
  // 状态
  const models = ref<LLMModel[]>([]);
  const loading = ref(false);

  // 计算属性
  const defaultModel = computed(() => {
    return models.value.find((m) => m.is_default) || null;
  });

  /**
   * 获取所有模型
   */
  async function fetchModels() {
    loading.value = true;
    try {
      models.value = await modelApi.getModels();
    } catch (error) {
      console.error('获取模型列表失败:', error);
    } finally {
      loading.value = false;
    }
  }

  /**
   * 创建模型
   */
  async function createModel(data: {
    display_name: string;
    provider: string;
    api_key: string;
    base_url?: string;
    model_name: string;
    temperature?: number;
    max_tokens?: number;
    is_default?: boolean;
  }) {
    await modelApi.createModel(data);
    await fetchModels();
  }

  /**
   * 更新模型
   */
  async function updateModel(id: number, data: Partial<LLMModel>) {
    await modelApi.updateModel(id, data);
    await fetchModels();
  }

  /**
   * 删除模型
   */
  async function deleteModel(id: number) {
    await modelApi.deleteModel(id);
    await fetchModels();
  }

  /**
   * 设置默认模型
   */
  async function setDefaultModel(id: number) {
    await modelApi.setDefaultModel(id);
    await fetchModels();
  }

  return {
    models,
    defaultModel,
    loading,
    fetchModels,
    createModel,
    updateModel,
    deleteModel,
    setDefaultModel,
  };
});
