<script setup lang="ts">
import { computed } from 'vue'
import DefaultLayout from '@/layouts/DefaultLayout.vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { User, Building2, Users } from 'lucide-vue-next'

const route = useRoute()
const authStore = useAuthStore()

const navItems = computed(() => {
  const items = [
    { to: '/account/profile', label: 'Профиль', name: 'account-profile', icon: User },
    { to: '/account/properties', label: 'Недвижимость', name: 'account-properties', icon: Building2 },
  ]
  if (authStore.isAdmin) {
    items.push({ to: '/account/users', label: 'Пользователи', name: 'admin-users', icon: Users })
  }
  return items
})

function isActive(name: string): boolean {
  return route.name === name
}
</script>

<template>
  <DefaultLayout>
    <div class="flex flex-col gap-6 md:flex-row">
      <nav class="flex gap-2 md:w-56 md:shrink-0 md:flex-col">
        <RouterLink
          v-for="item in navItems"
          :key="item.name"
          :to="item.to"
          class="flex items-center gap-2.5 rounded-lg px-4 py-2.5 text-sm font-medium transition-colors"
          :class="
            isActive(item.name)
              ? 'bg-primary-50 text-primary'
              : 'text-text-secondary hover:bg-slate-100 hover:text-text-primary'
          "
        >
          <component :is="item.icon" class="h-4 w-4" />
          {{ item.label }}
        </RouterLink>
      </nav>

      <div class="min-w-0 flex-1">
        <RouterView />
      </div>
    </div>
  </DefaultLayout>
</template>
