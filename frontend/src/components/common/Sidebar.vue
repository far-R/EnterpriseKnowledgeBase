<template>
  <aside class="app-sidebar" :class="{ collapsed }">
    <!-- 品牌区：渐变圆角方块 Logo -->
    <div class="sidebar-brand">
      <div class="brand-mark">
        <el-icon :size="19"><Reading /></el-icon>
      </div>
      <div v-show="!collapsed" class="brand-text">
        <div class="brand-name">知源</div>
        <div class="brand-tag">企业知识中枢</div>
      </div>
    </div>

    <!-- 导航区：分组标题 + 胶囊选中态 -->
    <nav class="sidebar-nav">
      <template v-for="group in navGroups" :key="group.title">
        <div v-show="!collapsed" class="group-label">{{ group.title }}</div>
        <el-menu
          :default-active="activeMenu"
          :collapse="collapsed"
          :collapse-transition="false"
          router
        >
          <el-menu-item v-for="item in group.items" :key="item.path" :index="item.path">
            <el-icon><component :is="item.icon" /></el-icon>
            <template #title>{{ item.title }}</template>
          </el-menu-item>
        </el-menu>
      </template>
    </nav>

    <!-- 底部账户条 -->
    <div class="sidebar-foot">
      <div class="foot-avatar">{{ initial }}</div>
      <div v-show="!collapsed" class="foot-info">
        <div class="foot-name">{{ authStore.user?.display_name || '用户' }}</div>
        <div class="foot-role">{{ roleLabel }}</div>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAppStore } from '@/stores/app'
import { useAuthStore } from '@/stores/auth'
import {
  Reading,
  HomeFilled,
  Collection,
  Files,
  Upload,
  ChatDotRound,
  Search,
  UserFilled,
  Setting,
  Notebook,
  DataAnalysis,
  Tools,
} from '@element-plus/icons-vue'

const route = useRoute()
const appStore = useAppStore()
const authStore = useAuthStore()

const collapsed = computed(() => appStore.sidebarCollapsed)

const ROLE_LABELS = {
  super_admin: '超级管理员',
  admin: '运维管理员',
  employee: '普通员工',
  guest: '访客',
}

const roleLabel = computed(() => ROLE_LABELS[authStore.user?.role] || '成员')

const initial = computed(() => {
  const name = authStore.user?.display_name || authStore.user?.username || 'U'
  return name.charAt(0).toUpperCase()
})

// 导航分组：管理组按权限过滤
const navGroups = computed(() => {
  const groups = [
    {
      title: '常用',
      items: [
        { path: '/dashboard', title: '首页', icon: HomeFilled },
        { path: '/knowledge', title: '知识库', icon: Collection },
        { path: '/documents', title: '文档管理', icon: Files },
        { path: '/documents/upload', title: '上传文档', icon: Upload },
      ],
    },
    {
      title: '智能',
      items: [
        { path: '/query', title: '智能问答', icon: ChatDotRound },
        { path: '/search', title: '检索中心', icon: Search },
      ],
    },
  ]

  const manage = []
  if (authStore.isAdmin) {
    manage.push(
      { path: '/users', title: '用户管理', icon: UserFilled },
      { path: '/users/roles', title: '角色权限', icon: Setting },
    )
  }
  manage.push(
    { path: '/logs/operations', title: '操作日志', icon: Notebook },
    { path: '/logs/queries', title: '问答统计', icon: DataAnalysis },
  )
  if (authStore.isAdmin) {
    manage.push({ path: '/settings', title: '系统设置', icon: Tools })
  }

  groups.push({ title: '管理', items: manage })
  return groups
})

// 子页面（如 /knowledge/cat_xxx、/documents/doc_xxx）也要点亮所属的一级入口。
// 取最长前缀匹配，这样 /documents/upload 命中自己而非 /documents。
const activeMenu = computed(() => {
  const paths = navGroups.value.flatMap((g) => g.items.map((i) => i.path))
  const matched = paths
    .filter((p) => route.path === p || route.path.startsWith(`${p}/`))
    .sort((a, b) => b.length - a.length)
  return matched[0] || route.path
})
</script>

<style scoped>
.sidebar-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  height: var(--navbar-h);
  padding: 0 18px;
  flex-shrink: 0;
}

.brand-mark {
  width: 32px;
  height: 32px;
  flex-shrink: 0;
  border-radius: var(--r-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  background: linear-gradient(135deg, #5ac8fa, #007aff 55%, #5856d6);
  box-shadow: 0 2px 8px rgba(0, 122, 255, 0.3);
}

.brand-text {
  min-width: 0;
}

.brand-name {
  font-size: var(--fs-title3);
  font-weight: var(--fw-bold);
  letter-spacing: var(--tracking-snug);
  color: var(--label-primary);
  line-height: 1.2;
  white-space: nowrap;
}

.brand-tag {
  font-size: var(--fs-caption);
  color: var(--label-tertiary);
  white-space: nowrap;
}

.app-sidebar.collapsed .sidebar-brand {
  justify-content: center;
  padding: 0;
}

/* 分组之间留白 */
.sidebar-nav .group-label {
  margin-top: 14px;
}
.sidebar-nav .group-label:first-child {
  margin-top: 4px;
}

.app-sidebar.collapsed .sidebar-nav {
  padding-top: 12px;
}

/* 底部账户条 */
.sidebar-foot {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 18px;
  border-top: 1px solid var(--separator);
}

.foot-avatar {
  width: 30px;
  height: 30px;
  flex-shrink: 0;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: var(--fs-subhead);
  font-weight: var(--fw-semibold);
  color: #fff;
  background: linear-gradient(135deg, var(--ios-blue-light), var(--ios-blue));
}

.foot-info {
  min-width: 0;
}

.foot-name {
  font-size: var(--fs-subhead);
  font-weight: var(--fw-medium);
  color: var(--label-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.foot-role {
  font-size: var(--fs-caption);
  color: var(--label-tertiary);
  white-space: nowrap;
}

.app-sidebar.collapsed .sidebar-foot {
  justify-content: center;
  padding: 12px 0;
}
</style>
