import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as apiLogin, getMe } from '@/api/auth'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))
  const token = ref(localStorage.getItem('token') || '')

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => ['super_admin', 'admin'].includes(user.value?.role))
  const permissions = computed(() => {
    // 简化权限判断 - 基于角色
    const role = user.value?.role
    if (role === 'super_admin') return ['*']
    if (role === 'admin') return ['*']
    if (role === 'employee') return ['document:view', 'query:ask', 'query:history']
    return []
  })

  function hasPermission(perm) {
    return permissions.value.includes('*') || permissions.value.includes(perm)
  }

  async function login(credentials) {
    const res = await apiLogin(credentials)
    token.value = res.access_token
    user.value = res.user
    localStorage.setItem('token', res.access_token)
    localStorage.setItem('user', JSON.stringify(res.user))
    return res
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  async function fetchUser() {
    try {
      const res = await getMe()
      user.value = res
      localStorage.setItem('user', JSON.stringify(res))
    } catch {
      logout()
    }
  }

  return { user, token, isLoggedIn, isAdmin, permissions, hasPermission, login, logout, fetchUser }
})
