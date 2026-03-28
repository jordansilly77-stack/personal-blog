/**
 * 认证 Store：保存 user / token / isAdmin，持久化到 localStorage。
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '../api/auth.js'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))
  const token = ref(localStorage.getItem('access_token') || null)

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => user.value?.is_admin === true)

  function _persist() {
    if (token.value) localStorage.setItem('access_token', token.value)
    else localStorage.removeItem('access_token')
    if (user.value) localStorage.setItem('user', JSON.stringify(user.value))
    else localStorage.removeItem('user')
  }

  async function login(email, password) {
    const res = await authApi.login({ email, password })
    token.value = res.data.access_token
    user.value = res.data.user
    _persist()
  }

  async function register(username, email, password) {
    await authApi.register({ username, email, password })
    await login(email, password)
  }

  function logout() {
    token.value = null
    user.value = null
    _persist()
  }

  async function fetchMe() {
    try {
      const res = await authApi.getMe()
      user.value = res.data
      _persist()
    } catch {
      logout()
    }
  }

  // 监听 401 全局事件
  window.addEventListener('auth:logout', logout)

  return { user, token, isLoggedIn, isAdmin, login, register, logout, fetchMe }
})
