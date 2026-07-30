import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'

import App from './App.vue'
import router from './router'
// 样式加载顺序：令牌 → 兼容映射 → EP 覆盖 → 基础层 → 布局 → 对话
import './styles/tokens.css'
import './styles/variables.css'
import './styles/element-ios.css'
import './styles/base.css'
import './styles/layout.css'
import './styles/chat.css'

const app = createApp(App)

// 注册所有 Element Plus 图标
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

app.use(createPinia())
app.use(router)
app.use(ElementPlus, { locale: undefined })
app.mount('#app')
