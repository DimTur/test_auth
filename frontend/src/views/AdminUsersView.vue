<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { isAxiosError } from 'axios'
import { Pencil } from 'lucide-vue-next'
import * as adminApi from '@/api/endpoints/admin'
import BaseButton from '@/components/ui/BaseButton.vue'
import type { AdminUser, Role } from '@/types/admin'
import type { ApiErrorResponse } from '@/types/api'

const users = ref<AdminUser[]>([])
const roles = ref<Role[]>([])
const currentPage = ref(1)
const totalCount = ref(0)
const isLoading = ref(false)
const generalError = ref('')

const showRoleModal = ref(false)
const editingUser = ref<AdminUser | null>(null)
const selectedRoles = ref<string[]>([])
const savingRoles = ref(false)
const roleError = ref('')

const PAGE_SIZE = 20

function totalPages(): number {
  return Math.ceil(totalCount.value / PAGE_SIZE)
}

async function fetchUsers(page: number) {
  isLoading.value = true
  generalError.value = ''
  try {
    const { data } = await adminApi.getUsers(page)
    users.value = data.results
    totalCount.value = data.count
    currentPage.value = page
  } catch (err) {
    if (isAxiosError(err) && err.response?.data) {
      const apiErr = err.response.data as ApiErrorResponse
      generalError.value = apiErr.message || 'Не удалось загрузить пользователей'
    } else {
      generalError.value = 'Не удалось загрузить пользователей'
    }
  } finally {
    isLoading.value = false
  }
}

async function fetchRoles() {
  try {
    const { data } = await adminApi.getRoles()
    roles.value = data.data
  } catch {
    // roles will stay empty — modal will show empty list
  }
}

function formatDate(iso: string): string {
  return new Date(iso).toLocaleDateString('ru-RU', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
  })
}

function openRoleModal(user: AdminUser) {
  editingUser.value = user
  selectedRoles.value = [...user.roles]
  roleError.value = ''
  showRoleModal.value = true
}

function closeRoleModal() {
  if (savingRoles.value) return
  showRoleModal.value = false
  editingUser.value = null
}

function toggleRole(codename: string) {
  const idx = selectedRoles.value.indexOf(codename)
  if (idx === -1) {
    selectedRoles.value.push(codename)
  } else {
    selectedRoles.value.splice(idx, 1)
  }
}

async function saveRoles() {
  if (!editingUser.value) return
  savingRoles.value = true
  roleError.value = ''
  try {
    const { data } = await adminApi.updateUserRoles(editingUser.value.id, selectedRoles.value)
    const target = users.value.find((u) => u.id === editingUser.value!.id)
    if (target) {
      target.roles = data.data.roles
    }
    showRoleModal.value = false
    editingUser.value = null
  } catch (err) {
    if (isAxiosError(err) && err.response?.data) {
      const apiErr = err.response.data as ApiErrorResponse
      roleError.value = apiErr.message || 'Не удалось обновить роли'
    } else {
      roleError.value = 'Не удалось обновить роли'
    }
  } finally {
    savingRoles.value = false
  }
}

function onKeydown(e: KeyboardEvent) {
  if (e.key === 'Escape' && showRoleModal.value && !savingRoles.value) {
    closeRoleModal()
  }
}

onMounted(() => {
  fetchUsers(1)
  fetchRoles()
  document.addEventListener('keydown', onKeydown)
})

watch(showRoleModal, (open) => {
  document.body.style.overflow = open ? 'hidden' : ''
})

onUnmounted(() => {
  document.removeEventListener('keydown', onKeydown)
  document.body.style.overflow = ''
})
</script>

<template>
  <div>
    <h1 class="text-2xl font-bold text-text-primary">Пользователи</h1>

    <div v-if="generalError" class="mt-4 rounded-md bg-red-50 p-3 text-sm text-red-700">
      {{ generalError }}
    </div>

    <div v-if="isLoading && !users.length" class="mt-6 text-sm text-text-secondary">
      Загрузка...
    </div>

    <div v-else-if="!users.length" class="mt-6 rounded-lg border border-border bg-surface p-8 text-center">
      <p class="text-sm text-text-secondary">Пользователи не найдены.</p>
    </div>

    <template v-else>
      <div class="mt-6 overflow-x-auto">
        <table class="w-full text-left text-sm">
          <thead>
            <tr class="border-b border-border text-xs text-text-secondary">
              <th class="pb-3 pr-4 font-medium">Email</th>
              <th class="pb-3 pr-4 font-medium">Имя</th>
              <th class="pb-3 pr-4 font-medium">Роли</th>
              <th class="pb-3 pr-4 font-medium">Дата регистрации</th>
              <th class="pb-3 font-medium"></th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="u in users"
              :key="u.id"
              class="border-b border-border last:border-0"
            >
              <td class="py-3 pr-4 text-text-primary">{{ u.email }}</td>
              <td class="py-3 pr-4 text-text-primary">{{ u.display_name }}</td>
              <td class="py-3 pr-4">
                <div class="flex flex-wrap gap-1">
                  <span
                    v-for="role in u.roles"
                    :key="role"
                    class="inline-block rounded-full px-2.5 py-0.5 text-xs font-medium"
                    :class="
                      role === 'admin'
                        ? 'bg-violet-100 text-violet-700'
                        : 'bg-blue-100 text-blue-700'
                    "
                  >
                    {{ role }}
                  </span>
                  <span
                    v-if="!u.roles.length"
                    class="text-xs text-text-secondary"
                  >
                    —
                  </span>
                </div>
              </td>
              <td class="py-3 pr-4 text-text-secondary">{{ formatDate(u.created_at) }}</td>
              <td class="py-3">
                <button
                  type="button"
                  class="rounded p-1 text-text-secondary transition-colors hover:bg-primary-50 hover:text-primary"
                  title="Редактировать роли"
                  @click="openRoleModal(u)"
                >
                  <Pencil class="h-4 w-4" />
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="totalPages() > 1" class="mt-6 flex items-center justify-center gap-2">
        <button
          v-for="page in totalPages()"
          :key="page"
          class="flex h-8 w-8 items-center justify-center rounded-lg text-sm font-medium transition-colors"
          :class="
            page === currentPage
              ? 'bg-primary text-white'
              : 'text-text-secondary hover:bg-slate-100 hover:text-text-primary'
          "
          :disabled="isLoading"
          @click="fetchUsers(page)"
        >
          {{ page }}
        </button>
      </div>
    </template>

    <!-- Role edit modal -->
    <Teleport to="body">
      <Transition
        enter-active-class="transition duration-150 ease-out"
        enter-from-class="opacity-0"
        enter-to-class="opacity-100"
        leave-active-class="transition duration-100 ease-in"
        leave-from-class="opacity-100"
        leave-to-class="opacity-0"
      >
        <div
          v-if="showRoleModal"
          class="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
          @click.self="closeRoleModal"
        >
          <div
            class="w-full max-w-md rounded-xl border border-border bg-surface p-6 shadow-xl"
            role="dialog"
            aria-modal="true"
          >
            <h2 class="text-lg font-bold text-text-primary">Редактирование ролей</h2>
            <p class="mt-1 text-sm text-text-secondary">
              {{ editingUser?.display_name }} ({{ editingUser?.email }})
            </p>

            <div v-if="roleError" class="mt-3 rounded-md bg-red-50 p-2 text-sm text-red-700">
              {{ roleError }}
            </div>

            <div class="mt-4 space-y-2">
              <label
                v-for="role in roles"
                :key="role.codename"
                class="flex cursor-pointer items-center gap-3 rounded-lg border border-border px-3 py-2.5 transition-colors hover:bg-slate-50"
                :class="selectedRoles.includes(role.codename) && 'border-primary bg-primary-50'"
              >
                <input
                  type="checkbox"
                  :checked="selectedRoles.includes(role.codename)"
                  class="h-4 w-4 rounded border-gray-300 text-primary focus:ring-primary"
                  @change="toggleRole(role.codename)"
                />
                <div>
                  <div class="text-sm font-medium text-text-primary">{{ role.name }}</div>
                  <div v-if="role.description" class="text-xs text-text-secondary">{{ role.description }}</div>
                </div>
              </label>
            </div>

            <div class="mt-6 flex justify-end gap-3">
              <BaseButton variant="ghost" size="sm" :disabled="savingRoles" @click="closeRoleModal">
                Отмена
              </BaseButton>
              <BaseButton variant="primary" size="sm" :disabled="savingRoles" @click="saveRoles">
                <svg v-if="savingRoles" class="h-4 w-4 animate-spin" viewBox="0 0 24 24" fill="none">
                  <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" class="opacity-25" />
                  <path d="M4 12a8 8 0 018-8" stroke="currentColor" stroke-width="4" stroke-linecap="round" class="opacity-75" />
                </svg>
                Сохранить
              </BaseButton>
            </div>
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>
