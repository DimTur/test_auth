<script setup lang="ts">
import DefaultLayout from '@/layouts/DefaultLayout.vue'
import BaseButton from '@/components/ui/BaseButton.vue'
</script>

<template>
  <DefaultLayout>
    <div class="text-center">
      <h1 class="text-6xl font-bold text-border">404</h1>
      <p class="mt-4 text-lg text-text-secondary">Page not found</p>
      <BaseButton variant="outline" size="sm" to="/" class="mt-6">
        Go home
      </BaseButton>
    </div>
  </DefaultLayout>
</template>
