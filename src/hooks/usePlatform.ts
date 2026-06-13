/**
 * 平台相关组合式函数
 */
import { onMounted } from 'vue';
import { usePlatformStore } from '../stores/platform';

export function usePlatform() {
  const store = usePlatformStore();

  onMounted(async () => {
    if (store.platforms.length === 0) {
      await store.fetchPlatforms();
    }
  });

  return {
    platforms: store.platforms,
    currentPlatform: store.currentPlatform,
    currentPlatformKey: store.currentPlatformKey,
    activePlatforms: store.activePlatforms,
    loading: store.loading,
    setCurrentPlatform: store.setCurrentPlatform,
    createPlatform: store.createPlatform,
    updatePlatform: store.updatePlatform,
    deletePlatform: store.deletePlatform,
  };
}
