import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { authApi } from '@/api'
import { clearAuthStorage, readStoredToken, readStoredUser, saveAuthStorage } from '@/api/http'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(readStoredToken())
  const user = ref(readStoredUser())
  const verified = ref(false)

  const isAuthenticated = computed(() => Boolean(token.value))
  const username = computed(() => user.value?.username || 'admin')

  async function login(usernameInput, password, remember = true) {
    const res = await authApi.login({
      username: String(usernameInput || '').trim(),
      password: String(password || ''),
      remember,
    })
    const payload = res.data
    token.value = payload.access_token
    user.value = payload.user
    verified.value = true
    saveAuthStorage(payload.access_token, payload.user, remember)
    return payload
  }

  async function ensureVerified() {
    if (!token.value) return false
    if (verified.value) return true
    try {
      const res = await authApi.me({ silent: true, skipAuthRedirect: true })
      user.value = res.data
      verified.value = true
      return true
    } catch {
      clearSession()
      return false
    }
  }

  function clearSession() {
    token.value = ''
    user.value = null
    verified.value = false
    clearAuthStorage()
  }

  async function logout() {
    if (token.value) {
      try {
        await authApi.logout()
      } catch {
        /* 忽略网络异常，确保本地登出成功 */
      }
    }
    clearSession()
  }

  return {
    token,
    user,
    verified,
    isAuthenticated,
    username,
    login,
    ensureVerified,
    clearSession,
    logout,
  }
})
