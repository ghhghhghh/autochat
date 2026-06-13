/**
 * WebSocket状态管理
 */
import { defineStore } from 'pinia';
import { ref, onMounted, onUnmounted } from 'vue';
import { ElNotification } from 'element-plus';
import type { WsEvent } from '../types';

export const useWebSocketStore = defineStore('websocket', () => {
  // 状态
  const connected = ref(false);
  const lastEvent = ref<WsEvent | null>(null);
  let unsubscribe: (() => void) | null = null;

  /**
   * 初始化WebSocket监听
   */
  function init() {
    if (window.electronAPI) {
      unsubscribe = window.electronAPI.onPythonEvent((_event: any, data: WsEvent) => {
        lastEvent.value = data;
        handleEvent(data);
      });
      connected.value = true;
    }
  }

  /**
   * 处理WebSocket事件
   */
  function handleEvent(event: WsEvent) {
    switch (event.event) {
      case 'platform:login_expired':
        ElNotification({
          title: '登录过期',
          message: `平台 ${event.data.platform_key} 登录已过期，请重新登录`,
          type: 'warning',
          duration: 5000,
        });
        break;

      case 'script:captcha_required':
        ElNotification({
          title: '需要验证码',
          message: '脚本执行需要人工输入验证码',
          type: 'info',
          duration: 0,
        });
        break;

      case 'agent:reply_preview':
        ElNotification({
          title: 'Agent回复预览',
          message: event.data.reply?.substring(0, 100) + '...',
          type: 'info',
          duration: 5000,
        });
        break;

      case 'agent:error':
        ElNotification({
          title: 'Agent错误',
          message: event.data.message,
          type: 'error',
          duration: 5000,
        });
        break;

      case 'script:log':
        console.log(`[Script ${event.data.script_id}] ${event.data.message}`);
        break;
    }
  }

  /**
   * 清理
   */
  function cleanup() {
    if (unsubscribe) {
      unsubscribe();
      unsubscribe = null;
    }
    connected.value = false;
  }

  return {
    connected,
    lastEvent,
    init,
    cleanup,
  };
});
