/**
 * 路由配置
 */
import { createRouter, createWebHashHistory } from 'vue-router';

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    {
      path: '/',
      redirect: '/platforms',
    },
    {
      path: '/platforms',
      name: 'Platforms',
      component: () => import('../views/platforms/Platforms.vue'),
      meta: { title: '平台管理' },
    },
    {
      path: '/settings',
      name: 'Settings',
      component: () => import('../views/settings/Settings.vue'),
      meta: { title: '设置' },
    },
    {
      path: '/scripts',
      name: 'ScriptManager',
      component: () => import('../views/scripts/ScriptManager.vue'),
      meta: { title: '脚本管理' },
    },
  ],
});

export default router;
