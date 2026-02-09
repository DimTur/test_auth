<script setup lang="ts">
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'

const authStore = useAuthStore()
const router = useRouter()

async function handleLogout(): Promise<void> {
  await authStore.logout()
  router.push({ name: 'login' })
}
</script>

<template>
  <nav class="border-b border-border bg-white/80 backdrop-blur-sm">
    <div class="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 sm:px-6 lg:px-8">
      <RouterLink to="/" class="font-heading text-2xl font-bold text-text-primary">RealEstate</RouterLink>

      <div class="flex items-center gap-4">
        <template v-if="authStore.isAuthenticated">
          <RouterLink to="/account/properties" class="text-text-secondary hover:text-text-primary">Моя недвижимость</RouterLink>
          <RouterLink v-if="authStore.isAdmin" to="/account/users" class="text-text-secondary hover:text-text-primary">Пользователи</RouterLink>
          <RouterLink to="/account" class="text-text-secondary hover:text-text-primary">Личный кабинет</RouterLink>
          <button
            type="button"
            class="rounded-lg border border-border px-3 py-1.5 text-sm text-text-primary hover:bg-slate-50"
            @click="handleLogout"
          >
            Выйти
          </button>
        </template>
        <template v-else>
          <RouterLink to="/login" class="text-text-secondary hover:text-text-primary">Войти</RouterLink>
          <RouterLink
            to="/register"
            class="rounded-lg bg-primary px-3 py-1.5 text-sm font-medium text-white hover:bg-primary-light"
          >
            Зарегистрироваться
          </RouterLink>
        </template>
      </div>
    </div>
  </nav>
</template>
