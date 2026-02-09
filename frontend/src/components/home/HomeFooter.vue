<script setup lang="ts">
const currentYear = new Date().getFullYear()

const companyLinks = [
  { label: 'О нас', href: '#' },
  { label: 'Контакты', href: '#' },
]

const legalLinks = [
  { label: 'Политика обработки данных', href: '#' },
  { label: 'Пользовательское соглашение', href: '#' },
]
</script>

<template>
  <footer class="border-t border-border bg-bg text-text-secondary">
    <div class="mx-auto max-w-6xl px-4 py-12">
      <div class="grid gap-8 sm:grid-cols-2 lg:grid-cols-3">
        <div>
          <p class="font-heading text-lg font-bold text-text-primary">RealEstate</p>
          <p class="mt-3 text-sm leading-relaxed">
            Сервис управления объектами недвижимости.
          </p>
        </div>

        <div>
          <p class="mb-3 text-sm font-semibold text-text-primary">Компания</p>
          <ul class="space-y-2">
            <li v-for="link in companyLinks" :key="link.label">
              <a :href="link.href" class="text-sm transition-colors hover:text-primary">
                {{ link.label }}
              </a>
            </li>
          </ul>
        </div>

        <div>
          <p class="mb-3 text-sm font-semibold text-text-primary">Правовая информация</p>
          <ul class="space-y-2">
            <li v-for="link in legalLinks" :key="link.label">
              <a :href="link.href" class="text-sm transition-colors hover:text-primary">
                {{ link.label }}
              </a>
            </li>
          </ul>
        </div>
      </div>
    </div>

    <div class="border-t border-border">
      <div class="mx-auto flex max-w-6xl flex-col items-center justify-between gap-3 px-4 py-4 sm:flex-row">
        <p class="text-xs">
          &copy; RealEstate {{ currentYear }}. Все права защищены
        </p>
      </div>
    </div>
  </footer>
</template>
