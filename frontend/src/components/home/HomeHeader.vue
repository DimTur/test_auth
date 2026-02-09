<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import BaseButton from '@/components/ui/BaseButton.vue'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const scrolled = ref(false)
const dropdownOpen = ref(false)

function onScroll() {
  scrolled.value = window.scrollY > 10
}

function toggleDropdown() {
  dropdownOpen.value = !dropdownOpen.value
}

function closeDropdown() {
  dropdownOpen.value = false
}

async function handleLogout() {
  closeDropdown()
  await authStore.logout()
  await router.push('/')
}

function onClickOutside(e: MouseEvent) {
  const target = e.target as HTMLElement
  if (!target.closest('[data-user-menu]')) {
    dropdownOpen.value = false
  }
}

onMounted(() => {
  window.addEventListener('scroll', onScroll, { passive: true })
  document.addEventListener('click', onClickOutside)
})

onUnmounted(() => {
  window.removeEventListener('scroll', onScroll)
  document.removeEventListener('click', onClickOutside)
})
</script>

<template>
  <header
    class="sticky top-0 z-50 border-b border-border bg-white/80 backdrop-blur-sm transition-shadow duration-200"
    :class="scrolled && 'shadow-sm'"
  >
    <div class="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
      <RouterLink to="/" class="font-heading text-2xl font-bold text-text-primary">
        RealEstate
      </RouterLink>

      <nav class="flex items-center gap-2">
        <template v-if="authStore.initialized && authStore.isAuthenticated">
          <BaseButton variant="outline" size="sm" to="/account/properties">
            Моя недвижимость
          </BaseButton>
        </template>

        <template v-if="authStore.initialized && !authStore.isAuthenticated">
          <BaseButton variant="primary" size="sm" to="/register">
            Зарегистрироваться
          </BaseButton>
          <BaseButton variant="outline" size="sm" to="/login">
            Войти
          </BaseButton>
        </template>

        <div v-else-if="authStore.initialized && authStore.isAuthenticated" class="relative" data-user-menu>
          <button
            @click="toggleDropdown"
            class="flex items-center gap-2 rounded-full border border-border py-1 pl-1 pr-3 transition-colors hover:bg-slate-50"
          >
            <img
              v-if="authStore.user?.avatar_url"
              :src="authStore.user.avatar_url"
              alt=""
              class="h-8 w-8 rounded-full object-cover"
            />
            <span
              v-else
              class="flex h-8 w-8 items-center justify-center rounded-full bg-primary-50 text-sm font-medium text-primary"
            >
              {{ authStore.user?.display_name?.charAt(0)?.toUpperCase() || '?' }}
            </span>
            <span class="text-sm font-medium text-text-primary">{{ authStore.user?.display_name }}</span>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-text-secondary"><polyline points="6 9 12 15 18 9"/></svg>
          </button>

          <Transition
            enter-active-class="transition duration-100 ease-out"
            enter-from-class="scale-95 opacity-0"
            enter-to-class="scale-100 opacity-100"
            leave-active-class="transition duration-75 ease-in"
            leave-from-class="scale-100 opacity-100"
            leave-to-class="scale-95 opacity-0"
          >
            <div
              v-if="dropdownOpen"
              class="absolute right-0 top-full mt-2 w-48 rounded-lg border border-border bg-surface py-1 shadow-lg"
            >
              <RouterLink
                to="/account"
                class="block px-4 py-2 text-sm text-text-primary transition-colors hover:bg-slate-50"
                @click="closeDropdown"
              >
                Личный кабинет
              </RouterLink>
              <div class="my-1 border-t border-border" />
              <button
                @click="handleLogout"
                class="block w-full px-4 py-2 text-left text-sm text-red-600 transition-colors hover:bg-red-50"
              >
                Выйти
              </button>
            </div>
          </Transition>
        </div>
      </nav>
    </div>
  </header>

  <section class="border-b border-border bg-white pb-12 pt-10">
    <div class="mx-auto max-w-6xl px-4">
      <h1 class="font-heading text-3xl font-bold text-text-primary md:text-4xl">
        <template v-if="authStore.isAuthenticated">{{ authStore.user?.first_name }}, добро пожаловать!</template>
        <template v-else>Управляйте своей<br>недвижимостью</template>
      </h1>
      <p class="mt-2 text-base text-text-secondary">
        Учёт и управление объектами недвижимости в одном месте
      </p>
    </div>
  </section>
</template>
