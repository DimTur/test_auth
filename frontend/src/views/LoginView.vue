<script setup lang="ts">
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Eye, EyeOff } from 'lucide-vue-next'
import AuthLayout from '@/layouts/AuthLayout.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import { useAuthStore } from '@/stores/auth'
import type { ApiErrorResponse } from '@/types/api'
import { isAxiosError } from 'axios'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const email = ref('')
const password = ref('')
const showPassword = ref(false)
const loading = ref(false)
const errors = ref<Record<string, string[]>>({})
const generalError = ref('')

async function onSubmit() {
  errors.value = {}
  generalError.value = ''
  loading.value = true

  try {
    await authStore.login({ email: email.value, password: password.value })
    const redirect = (route.query.redirect as string) || '/'
    await router.push(redirect)
  } catch (err) {
    if (isAxiosError(err) && err.response?.data) {
      const data = err.response.data as ApiErrorResponse
      if (data.errors) {
        errors.value = data.errors
      }
      if (data.code === 'authentication_failed') {
        generalError.value = 'Неверный email или пароль'
      } else if (data.message) {
        generalError.value = data.message
      }
    } else {
      generalError.value = 'An unexpected error occurred'
    }
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <AuthLayout>
    <h1 class="mb-6 text-2xl font-bold text-text-primary">Вход</h1>

    <div v-if="generalError" class="mb-4 rounded-md bg-red-50 p-3 text-sm text-red-700">
      {{ generalError }}
    </div>

    <form @submit.prevent="onSubmit" class="space-y-4">
      <div>
        <label for="email" class="mb-1 block text-sm font-medium text-text-primary">Email</label>
        <input
          id="email"
          v-model="email"
          type="email"
          required
          autocomplete="email"
          class="w-full rounded-lg border border-border bg-white px-3 py-2 text-sm transition-colors focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary/30"
        />
        <p v-if="errors.email" class="mt-1 text-xs text-red-600">{{ errors.email[0] }}</p>
      </div>

      <div>
        <label for="password" class="mb-1 block text-sm font-medium text-text-primary">Пароль</label>
        <div class="relative">
          <input
            id="password"
            v-model="password"
            :type="showPassword ? 'text' : 'password'"
            required
            autocomplete="current-password"
            class="w-full rounded-lg border border-border bg-white px-3 py-2 pr-10 text-sm transition-colors focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary/30"
          />
          <button
            type="button"
            @click="showPassword = !showPassword"
            class="absolute inset-y-0 right-0 flex items-center pr-3 text-text-secondary hover:text-text-primary"
            :aria-label="showPassword ? 'Скрыть пароль' : 'Показать пароль'"
          >
            <EyeOff v-if="showPassword" class="h-[18px] w-[18px]" />
            <Eye v-else class="h-[18px] w-[18px]" />
          </button>
        </div>
        <p v-if="errors.password" class="mt-1 text-xs text-red-600">{{ errors.password[0] }}</p>
      </div>

      <BaseButton
        variant="primary"
        size="md"
        :disabled="loading"
        class="w-full"
      >
        <svg v-if="loading" class="h-4 w-4 animate-spin" viewBox="0 0 24 24" fill="none">
          <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" class="opacity-25" />
          <path d="M4 12a8 8 0 018-8" stroke="currentColor" stroke-width="4" stroke-linecap="round" class="opacity-75" />
        </svg>
        {{ loading ? 'Вход...' : 'Войти' }}
      </BaseButton>
    </form>

    <p class="mt-6 text-center text-sm text-text-secondary">
      Нет аккаунта?
      <RouterLink to="/register" class="font-medium text-primary hover:text-primary-light">
        Зарегистрироваться
      </RouterLink>
    </p>
  </AuthLayout>
</template>
