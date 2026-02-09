<template>
  <div class="flex min-h-screen flex-col bg-bg">
    <header class="border-b border-border bg-white">
      <div class="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
        <RouterLink to="/" class="font-heading text-2xl font-bold text-text-primary">
          RealEstate
        </RouterLink>
      </div>
    </header>

    <main class="flex flex-1 items-center justify-center px-4 py-8">
      <div class="w-full max-w-md">
        <div class="rounded-lg border border-border bg-surface p-8 shadow-sm">
          <slot />
        </div>
      </div>
    </main>

    <footer class="border-t border-border bg-bg py-6 text-center text-sm text-text-secondary">
      <p>
        Входя в аккаунт или создавая его, вы соглашаетесь с нашими
        <RouterLink to="/terms" class="text-primary hover:underline">Условиями использования</RouterLink>
        и
        <RouterLink to="/privacy" class="text-primary hover:underline">Политикой конфиденциальности</RouterLink>
      </p>
      <p class="mt-2">
        Все права защищены. Copyright (2026) – RealEstate
      </p>
    </footer>
  </div>
</template>
