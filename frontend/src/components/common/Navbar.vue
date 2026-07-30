<template>
  <header class="app-navbar" :class="{ 'is-scrolled': scrolled }">
    <button class="icon-btn" :title="collapsed ? '展开侧栏' : '收起侧栏'" @click="appStore.toggleSidebar">
      <el-icon :size="17">
        <Expand v-if="collapsed" />
        <Fold v-else />
      </el-icon>
    </button>

    <span class="nav-title">{{ pageTitle }}</span>

    <div class="nav-right">
      <el-dropdown trigger="click" @command="handleCommand">
        <button class="account-btn">
          <span class="account-avatar">{{ initial }}</span>
          <span class="account-name">{{ authStore.user?.display_name || '用户' }}</span>
          <el-icon :size="12" class="account-caret"><ArrowDown /></el-icon>
        </button>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item command="profile">
              <el-icon><User /></el-icon>个人信息
            </el-dropdown-item>
            <el-dropdown-item divided command="logout">
              <el-icon><SwitchButton /></el-icon>退出登录
            </el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </div>
  </header>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useAppStore } from '@/stores/app'
import { Fold, Expand, ArrowDown, SwitchButton, User } from '@element-plus/icons-vue'

defineProps({
  scrolled: { type: Boolean, default: false },
})

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const appStore = useAppStore()

const collapsed = computed(() => appStore.sidebarCollapsed)
const pageTitle = computed(() => route.meta?.title || '')

const initial = computed(() => {
  const name = authStore.user?.display_name || authStore.user?.username || 'U'
  return name.charAt(0).toUpperCase()
})

function handleCommand(command) {
  if (command === 'logout') {
    authStore.logout()
    router.push('/login')
  }
}
</script>

<style scoped>
/* 圆形图标按钮 */
.icon-btn {
  width: 30px;
  height: 30px;
  flex-shrink: 0;
  border: none;
  border-radius: 50%;
  background: transparent;
  color: var(--label-secondary);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: background-color var(--dur-fast) var(--ease-out-ios),
    transform var(--dur-fast) var(--ease-out-ios);
}

.icon-btn:hover {
  background: var(--fill-quaternary);
  color: var(--label-primary);
}

.icon-btn:active {
  transform: scale(0.92);
}

.nav-title {
  font-size: var(--fs-title3);
  font-weight: var(--fw-semibold);
  letter-spacing: var(--tracking-snug);
  color: var(--label-primary);
}

.nav-right {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 8px;
}

/* 账户胶囊按钮 */
.account-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 4px 10px 4px 4px;
  border: none;
  border-radius: var(--r-pill);
  background: transparent;
  cursor: pointer;
  font-family: var(--font-sans);
  transition: background-color var(--dur-fast) var(--ease-out-ios);
}

.account-btn:hover {
  background: var(--fill-quaternary);
}

.account-avatar {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: var(--fs-footnote);
  font-weight: var(--fw-semibold);
  color: #fff;
  background: linear-gradient(135deg, var(--ios-blue-light), var(--ios-blue));
}

.account-name {
  font-size: var(--fs-subhead);
  font-weight: var(--fw-medium);
  color: var(--label-primary);
}

.account-caret {
  color: var(--label-tertiary);
}

@media (max-width: 700px) {
  .account-name {
    display: none;
  }
}
</style>
