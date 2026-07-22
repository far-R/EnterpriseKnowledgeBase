<template>
  <div class="app-sidebar" :class="{ collapsed: appStore.sidebarCollapsed }">
    <div class="sidebar-logo">
      <el-icon :size="24" color="#409eff"><Collection /></el-icon>
      <span v-show="!appStore.sidebarCollapsed" class="logo-text">知识库系统</span>
    </div>
    <el-menu
      :default-active="route.path"
      :collapse="appStore.sidebarCollapsed"
      :collapse-transition="false"
      background-color="#1d1e1f"
      text-color="#bfcbd9"
      active-text-color="#ffffff"
      router
    >
      <el-menu-item index="/dashboard">
        <el-icon><HomeFilled /></el-icon>
        <template #title>首页</template>
      </el-menu-item>
      <el-menu-item index="/knowledge">
        <el-icon><Collection /></el-icon>
        <template #title>知识库管理</template>
      </el-menu-item>
      <el-menu-item index="/documents">
        <el-icon><Documents /></el-icon>
        <template #title>文档管理</template>
      </el-menu-item>
      <el-menu-item index="/documents/upload">
        <el-icon><Upload /></el-icon>
        <template #title>上传文档</template>
      </el-menu-item>
      <el-menu-item index="/query">
        <el-icon><ChatDotRound /></el-icon>
        <template #title>智能问答</template>
      </el-menu-item>
      <el-menu-item index="/search">
        <el-icon><Search /></el-icon>
        <template #title>检索中心</template>
      </el-menu-item>

      <el-divider style="border-color: #333; margin: 8px 16px" />

      <el-menu-item v-if="authStore.isAdmin" index="/users">
        <el-icon><UserFilled /></el-icon>
        <template #title>用户管理</template>
      </el-menu-item>
      <el-menu-item v-if="authStore.isAdmin" index="/users/roles">
        <el-icon><Setting /></el-icon>
        <template #title>角色权限</template>
      </el-menu-item>
      <el-menu-item index="/logs/operations">
        <el-icon><Notebook /></el-icon>
        <template #title>操作日志</template>
      </el-menu-item>
      <el-menu-item index="/logs/queries">
        <el-icon><DataAnalysis /></el-icon>
        <template #title>问答统计</template>
      </el-menu-item>
      <el-menu-item v-if="authStore.isAdmin" index="/settings">
        <el-icon><Tools /></el-icon>
        <template #title>系统设置</template>
      </el-menu-item>
    </el-menu>
  </div>
</template>

<script setup>
import { useRoute } from 'vue-router'
import { useAppStore } from '@/stores/app'
import { useAuthStore } from '@/stores/auth'

const route = useRoute()
const appStore = useAppStore()
const authStore = useAuthStore()
</script>

<style scoped>
.sidebar-logo {
  height: 56px;
  display: flex;
  align-items: center;
  padding: 0 16px;
  gap: 10px;
  border-bottom: 1px solid #2d2d2d;
}
.logo-text {
  font-size: 16px;
  font-weight: 600;
  color: #fff;
  white-space: nowrap;
}
.app-sidebar.collapsed .sidebar-logo {
  justify-content: center;
  padding: 0;
}
.el-divider {
  border-color: #333 !important;
}
</style>
