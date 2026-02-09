import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import * as authApi from '@/api/endpoints/auth'
import * as usersApi from '@/api/endpoints/users'
import { setAccessToken } from '@/api/token'
import type { User, LoginRequest, RegisterRequest } from '@/types/auth'

const SESSION_FLAG = 'has_session'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const initialized = ref(false)
  const isAuthenticated = computed(() => !!user.value)
  const roles = computed(() => user.value?.roles ?? [])
  const isAdmin = computed(() => roles.value.includes('admin'))

  function hasRole(codename: string): boolean {
    return roles.value.includes(codename)
  }

  let _initPromise: Promise<void> | null = null

  async function initAuth(): Promise<void> {
    if (initialized.value) return
    if (_initPromise) return _initPromise

    _initPromise = (async () => {
      try {
        if (!localStorage.getItem(SESSION_FLAG)) return

        const { data } = await authApi.refreshToken()
        setAccessToken(data.data.access_token)
        const profileRes = await usersApi.getProfile()
        user.value = profileRes.data.data
      } catch {
        setAccessToken(null)
        user.value = null
        localStorage.removeItem(SESSION_FLAG)
      } finally {
        initialized.value = true
      }
    })()
    return _initPromise
  }

  async function login(payload: LoginRequest): Promise<void> {
    const { data } = await authApi.login(payload)
    setAccessToken(data.data.access_token)
    user.value = data.data.user
    localStorage.setItem(SESSION_FLAG, '1')
  }

  async function register(payload: RegisterRequest): Promise<void> {
    const { data } = await authApi.register(payload)
    setAccessToken(data.data.access_token)
    user.value = data.data.user
    localStorage.setItem(SESSION_FLAG, '1')
  }

  async function logout(): Promise<void> {
    try {
      await authApi.logout()
    } finally {
      clearAuth()
    }
  }

  function clearAuth(): void {
    user.value = null
    setAccessToken(null)
    localStorage.removeItem(SESSION_FLAG)
  }

  function updateUser(data: Partial<User>): void {
    if (user.value) {
      Object.assign(user.value, data)
    }
  }

  return { user, initialized, isAuthenticated, roles, isAdmin, hasRole, initAuth, login, register, logout, clearAuth, updateUser }
})
