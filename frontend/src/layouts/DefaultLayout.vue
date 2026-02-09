<script setup lang="ts">
import TheNavbar from '@/components/TheNavbar.vue'

const currentYear = new Date().getFullYear()
</script>

<template>
  <div class="flex min-h-screen flex-col bg-bg">
    <TheNavbar />
    <main class="mx-auto w-full max-w-7xl flex-1 px-4 py-8 sm:px-6 lg:px-8">
      <slot />
    </main>
    <footer class="border-t border-border bg-bg py-6 text-center text-xs text-text-secondary">
      <p>
        <RouterLink to="/terms" class="hover:text-primary">Условия использования</RouterLink>
        <span class="mx-2">&middot;</span>
        <RouterLink to="/privacy" class="hover:text-primary">Политика конфиденциальности</RouterLink>
      </p>
      <p class="mt-2">&copy; RealEstate {{ currentYear }}. Все права защищены</p>
    </footer>
  </div>
</template>
