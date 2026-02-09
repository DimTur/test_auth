<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { isAxiosError } from 'axios'
import BaseButton from '@/components/ui/BaseButton.vue'
import ConfirmModal from '@/components/ui/ConfirmModal.vue'
import { useAuthStore } from '@/stores/auth'
import * as usersApi from '@/api/endpoints/users'
import type { UserProfile } from '@/types/auth'
import type { ApiErrorResponse } from '@/types/api'

const router = useRouter()
const authStore = useAuthStore()

const profile = ref<UserProfile | null>(null)
const loading = ref(true)
const editing = ref(false)
const saving = ref(false)
const deleting = ref(false)
const showSaveModal = ref(false)
const showDeleteModal = ref(false)
const errors = ref<Record<string, string[]>>({})
const generalError = ref('')

const form = ref({
  first_name: '',
  last_name: '',
  phone: '',
})

const RU_PHONE_REGEX = /^\+7\d{10}$/

async function fetchProfile() {
  loading.value = true
  generalError.value = ''
  try {
    const { data } = await usersApi.getProfile()
    profile.value = data.data
  } catch {
    generalError.value = 'Не удалось загрузить профиль'
  } finally {
    loading.value = false
  }
}

function startEdit() {
  if (!profile.value) return
  form.value = {
    first_name: profile.value.first_name,
    last_name: profile.value.last_name,
    phone: profile.value.phone,
  }
  errors.value = {}
  generalError.value = ''
  editing.value = true
}

function cancelEdit() {
  editing.value = false
  errors.value = {}
  generalError.value = ''
}

function normalizePhone(raw: string): string {
  const digits = raw.replace(/\D/g, '')
  if (digits.startsWith('8') && digits.length === 11) {
    return '+7' + digits.slice(1)
  }
  if (digits.startsWith('7') && digits.length === 11) {
    return '+' + digits
  }
  if (digits.length === 10) {
    return '+7' + digits
  }
  return raw
}

function validateForm(): boolean {
  const e: Record<string, string[]> = {}
  if (form.value.phone) {
    form.value.phone = normalizePhone(form.value.phone)
    if (!RU_PHONE_REGEX.test(form.value.phone)) {
      e.phone = ['Введите корректный номер телефона (10 цифр, например 9101234567)']
    }
  }
  errors.value = e
  return Object.keys(e).length === 0
}

function requestSave() {
  if (!validateForm()) return
  showSaveModal.value = true
}

async function confirmSave() {
  saving.value = true
  generalError.value = ''
  try {
    const { data } = await usersApi.updateProfile(form.value)
    profile.value = data.data
    authStore.updateUser({
      first_name: data.data.first_name,
      last_name: data.data.last_name,
      display_name: data.data.display_name,
      avatar_url: data.data.avatar_url,
    })
    editing.value = false
    showSaveModal.value = false
  } catch (err) {
    showSaveModal.value = false
    if (isAxiosError(err) && err.response?.data) {
      const apiErr = err.response.data as ApiErrorResponse
      if (apiErr.errors) errors.value = apiErr.errors
      generalError.value = apiErr.message || 'Не удалось сохранить изменения'
    } else {
      generalError.value = 'Не удалось сохранить изменения'
    }
  } finally {
    saving.value = false
  }
}

async function confirmDelete() {
  deleting.value = true
  try {
    await usersApi.deleteAccount()
    authStore.clearAuth()
    await router.push('/')
  } catch (err) {
    showDeleteModal.value = false
    if (isAxiosError(err) && err.response?.data) {
      const apiErr = err.response.data as ApiErrorResponse
      generalError.value = apiErr.message || 'Не удалось удалить аккаунт'
    } else {
      generalError.value = 'Не удалось удалить аккаунт'
    }
  } finally {
    deleting.value = false
  }
}

function formatDate(iso: string): string {
  return new Date(iso).toLocaleDateString('ru-RU', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  })
}

onMounted(fetchProfile)
</script>

<template>
  <div>
    <h1 class="text-2xl font-bold text-text-primary">Профиль</h1>

    <div v-if="loading" class="mt-6 text-sm text-text-secondary">Загрузка...</div>

    <div v-else-if="generalError && !profile" class="mt-4 rounded-md bg-red-50 p-3 text-sm text-red-700">
      {{ generalError }}
    </div>

    <template v-else-if="profile">
      <div v-if="generalError" class="mt-4 rounded-md bg-red-50 p-3 text-sm text-red-700">
        {{ generalError }}
      </div>

      <!-- Display mode -->
      <div v-if="!editing" class="mt-6 space-y-6">
        <!-- Personal info card -->
        <section class="rounded-lg border border-border bg-surface p-5">
          <h2 class="mb-4 text-sm font-semibold text-text-primary">Личные данные</h2>
          <dl class="grid gap-4 sm:grid-cols-2">
            <div>
              <dt class="text-xs font-medium text-text-secondary">Имя</dt>
              <dd class="mt-0.5 text-sm text-text-primary">{{ profile.first_name || '—' }}</dd>
            </div>
            <div>
              <dt class="text-xs font-medium text-text-secondary">Фамилия</dt>
              <dd class="mt-0.5 text-sm text-text-primary">{{ profile.last_name || '—' }}</dd>
            </div>
            <div>
              <dt class="text-xs font-medium text-text-secondary">Телефон</dt>
              <dd class="mt-0.5 text-sm text-text-primary">{{ profile.phone || '—' }}</dd>
            </div>
          </dl>
        </section>

        <!-- Account info card -->
        <section class="rounded-lg border border-border bg-surface p-5">
          <h2 class="mb-4 text-sm font-semibold text-text-primary">Аккаунт</h2>
          <dl class="grid gap-4 sm:grid-cols-2">
            <div>
              <dt class="text-xs font-medium text-text-secondary">Email</dt>
              <dd class="mt-0.5 text-sm text-text-primary">{{ profile.email }}</dd>
            </div>
            <div>
              <dt class="text-xs font-medium text-text-secondary">Email подтверждён</dt>
              <dd class="mt-1">
                <span
                  class="inline-block rounded-full px-2.5 py-0.5 text-xs font-medium"
                  :class="profile.email_verified ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'"
                >
                  {{ profile.email_verified ? 'Да' : 'Нет' }}
                </span>
              </dd>
            </div>
            <div>
              <dt class="text-xs font-medium text-text-secondary">Дата регистрации</dt>
              <dd class="mt-0.5 text-sm text-text-primary">{{ formatDate(profile.created_at) }}</dd>
            </div>
          </dl>
        </section>

        <div>
          <BaseButton variant="primary" size="sm" @click="startEdit">Редактировать</BaseButton>
        </div>
      </div>

      <!-- Edit mode -->
      <form v-else class="mt-6 space-y-6" @submit.prevent="requestSave">
        <section class="rounded-lg border border-border bg-surface p-5">
          <h2 class="mb-4 text-sm font-semibold text-text-primary">Личные данные</h2>

          <div class="space-y-4">
            <div>
              <label for="first_name" class="mb-1 block text-sm font-medium text-text-primary">Имя</label>
              <input
                id="first_name"
                v-model="form.first_name"
                type="text"
                class="w-full rounded-lg border border-border px-3 py-2 text-sm transition-colors focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
              />
              <p v-if="errors.first_name" class="mt-1 text-xs text-red-600">{{ errors.first_name[0] }}</p>
            </div>

            <div>
              <label for="last_name" class="mb-1 block text-sm font-medium text-text-primary">Фамилия</label>
              <input
                id="last_name"
                v-model="form.last_name"
                type="text"
                class="w-full rounded-lg border border-border px-3 py-2 text-sm transition-colors focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
              />
              <p v-if="errors.last_name" class="mt-1 text-xs text-red-600">{{ errors.last_name[0] }}</p>
            </div>

            <div>
              <label for="phone" class="mb-1 block text-sm font-medium text-text-primary">Телефон</label>
              <input
                id="phone"
                v-model="form.phone"
                type="tel"
                class="w-full rounded-lg border border-border px-3 py-2 text-sm transition-colors focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
              />
              <p v-if="errors.phone" class="mt-1 text-xs text-red-600">{{ errors.phone[0] }}</p>
            </div>
          </div>
        </section>

        <section class="rounded-lg border border-border bg-surface p-5">
          <h2 class="mb-4 text-sm font-semibold text-text-primary">Аккаунт</h2>
          <dl class="grid gap-4 sm:grid-cols-2">
            <div>
              <dt class="text-xs font-medium text-text-secondary">Email</dt>
              <dd class="mt-0.5 text-sm text-text-primary">{{ profile.email }}</dd>
            </div>
            <div>
              <dt class="text-xs font-medium text-text-secondary">Email подтверждён</dt>
              <dd class="mt-1">
                <span
                  class="inline-block rounded-full px-2.5 py-0.5 text-xs font-medium"
                  :class="profile.email_verified ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'"
                >
                  {{ profile.email_verified ? 'Да' : 'Нет' }}
                </span>
              </dd>
            </div>
            <div>
              <dt class="text-xs font-medium text-text-secondary">Дата регистрации</dt>
              <dd class="mt-0.5 text-sm text-text-primary">{{ formatDate(profile.created_at) }}</dd>
            </div>
          </dl>
        </section>

        <div class="flex gap-3">
          <BaseButton variant="primary" size="sm" :disabled="saving">Сохранить</BaseButton>
          <BaseButton variant="ghost" size="sm" type="button" @click="cancelEdit">Отмена</BaseButton>
        </div>
      </form>

      <!-- Delete account -->
      <section class="mt-6 rounded-lg border border-red-200 bg-red-50/50 p-5">
        <h2 class="text-sm font-semibold text-red-600">Удаление аккаунта</h2>
        <p class="mt-1 text-sm text-text-secondary">
          Это действие нельзя отменить. Все данные будут удалены.
        </p>
        <BaseButton
          variant="ghost"
          size="sm"
          class="mt-3 text-red-600 hover:bg-red-100 hover:text-red-700"
          @click="showDeleteModal = true"
        >
          Удалить аккаунт
        </BaseButton>
      </section>
    </template>

    <ConfirmModal
      :open="showSaveModal"
      title="Подтвердите изменения"
      message="Вы уверены, что хотите сохранить изменения профиля?"
      confirm-label="Сохранить"
      confirm-variant="primary"
      :loading="saving"
      @confirm="confirmSave"
      @cancel="showSaveModal = false"
    />

    <ConfirmModal
      :open="showDeleteModal"
      title="Удаление аккаунта"
      message="Вы уверены? Это действие нельзя отменить. Все ваши данные будут безвозвратно удалены."
      confirm-label="Удалить"
      confirm-variant="danger"
      :loading="deleting"
      @confirm="confirmDelete"
      @cancel="showDeleteModal = false"
    />
  </div>
</template>
