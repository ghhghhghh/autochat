/**
 * Vue应用入口
 */
import { createApp } from 'vue';
import { createPinia } from 'pinia';
import ElementPlus from 'element-plus';
import * as ElementPlusIconsVue from '@element-plus/icons-vue';
import 'element-plus/dist/index.css';

import App from './App.vue';
import router from './router';
import './styles/index.scss';

// 创建Vue应用
const app = createApp(App);

// 注册Pinia状态管理
app.use(createPinia());

// 注册路由
app.use(router);

// 注册Element Plus
app.use(ElementPlus, {
  size: 'default',
});

// 注册所有Element Plus图标
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component);
}

// 挂载应用
app.mount('#app');
