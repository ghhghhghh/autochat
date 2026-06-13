/**
 * WebSocket相关组合式函数
 */
import { onMounted, onUnmounted } from 'vue';
import { useWebSocketStore } from '../stores/websocket';

export function useWebSocket() {
  const store = useWebSocketStore();

  onMounted(() => {
    store.init();
  });

  onUnmounted(() => {
    store.cleanup();
  });

  return {
    connected: store.connected,
    lastEvent: store.lastEvent,
  };
}
