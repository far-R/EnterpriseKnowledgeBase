import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/login/LoginView.vue'),
    meta: { requiresAuth: false },
  },
  {
    path: '/',
    component: () => import('@/components/common/AppLayout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/DashboardView.vue'),
        meta: { title: '首页', icon: 'HomeFilled' },
      },
      {
        path: 'knowledge',
        name: 'KnowledgeBase',
        component: () => import('@/views/knowledge/KnowledgeBase.vue'),
        meta: { title: '知识库管理', icon: 'Collection' },
      },
      {
        path: 'knowledge/:id',
        name: 'KnowledgeTree',
        component: () => import('@/views/knowledge/KnowledgeTree.vue'),
        meta: { title: '分类目录', hidden: true },
      },
      {
        path: 'documents',
        name: 'DocumentList',
        component: () => import('@/views/document/DocumentList.vue'),
        meta: { title: '文档列表', icon: 'Documents' },
      },
      {
        path: 'documents/upload',
        name: 'DocumentUpload',
        component: () => import('@/views/document/DocumentUpload.vue'),
        meta: { title: '上传文档', icon: 'Upload' },
      },
      {
        path: 'documents/:id',
        name: 'DocumentDetail',
        component: () => import('@/views/document/DocumentDetail.vue'),
        meta: { title: '文档详情', hidden: true },
      },
      {
        path: 'documents/:id/versions',
        name: 'DocumentVersion',
        component: () => import('@/views/document/DocumentVersion.vue'),
        meta: { title: '版本管理', hidden: true },
      },
      {
        path: 'query',
        name: 'QueryChat',
        component: () => import('@/views/query/QueryChat.vue'),
        meta: { title: '智能问答', icon: 'ChatDotRound' },
      },
      {
        path: 'search',
        name: 'SearchResult',
        component: () => import('@/views/search/SearchResult.vue'),
        meta: { title: '检索中心', icon: 'Search' },
      },
      {
        path: 'users',
        name: 'UserList',
        component: () => import('@/views/user/UserList.vue'),
        meta: { title: '用户管理', icon: 'UserFilled', roles: ['super_admin', 'admin'] },
      },
      {
        path: 'users/roles',
        name: 'RoleManage',
        component: () => import('@/views/user/RoleManage.vue'),
        meta: { title: '角色权限', icon: 'Setting', roles: ['super_admin', 'admin'] },
      },
      {
        path: 'logs/operations',
        name: 'OperationLog',
        component: () => import('@/views/log/OperationLog.vue'),
        meta: { title: '操作日志', icon: 'Notebook' },
      },
      {
        path: 'logs/queries',
        name: 'QueryStatistics',
        component: () => import('@/views/log/QueryStatistics.vue'),
        meta: { title: '问答统计', icon: 'DataAnalysis' },
      },
      {
        path: 'settings',
        name: 'SystemSettings',
        component: () => import('@/views/settings/SystemSettings.vue'),
        meta: { title: '系统设置', icon: 'Tools' },
      },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// 路由守卫 - 检查登录态
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  if (to.meta.requiresAuth === false) {
    next()
  } else if (!token) {
    next('/login')
  } else {
    // 角色权限检查
    const user = JSON.parse(localStorage.getItem('user') || '{}')
    const allowedRoles = to.meta.roles
    if (allowedRoles && !allowedRoles.includes(user.role)) {
      next('/dashboard')
    } else {
      next()
    }
  }
})

export default router
