/**
 * 大模型相关组合式函数
 */
import { onMounted } from 'vue';
import { useModelStore } from '../stores/model';

export function useModel() {
  const store = useModelStore();

  onMounted(async () => {
    if (store.models.length === 0) {
      await store.fetchModels();
    }
  });

  return {
    models: store.models,
    defaultModel: store.defaultModel,
    loading: store.loading,
    fetchModels: store.fetchModels,
    createModel: store.createModel,
    updateModel: store.updateModel,
    deleteModel: store.deleteModel,
    setDefaultModel: store.setDefaultModel,
  };
}
