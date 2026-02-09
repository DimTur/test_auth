<script setup lang="ts">
import HomeHeader from '@/components/home/HomeHeader.vue'
import HomeFooter from '@/components/home/HomeFooter.vue'
</script>

<template>
  <div class="min-h-screen bg-bg">
    <HomeHeader />

    <section class="py-16">
      <div class="mx-auto max-w-6xl px-4">
        <h2 class="font-heading text-center text-2xl font-semibold text-text-primary">
          Управление недвижимостью
        </h2>
        <p class="mx-auto mt-4 max-w-2xl text-center text-sm text-text-secondary">
          Добавляйте, редактируйте и отслеживайте свои объекты недвижимости в одном месте.
          Квартиры, дома, участки и коммерческие помещения — всё под контролем.
        </p>

        <div class="mt-10 grid gap-8 sm:grid-cols-2 lg:grid-cols-3">
          <div class="rounded-xl border border-border bg-surface p-6 text-center">
            <div class="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-full bg-primary-50">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-primary"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>
            </div>
            <h3 class="font-heading text-base font-semibold text-text-primary">Учёт объектов</h3>
            <p class="mt-2 text-sm text-text-secondary">
              Ведите каталог своей недвижимости с подробной информацией о каждом объекте.
            </p>
          </div>

          <div class="rounded-xl border border-border bg-surface p-6 text-center">
            <div class="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-full bg-primary-50">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-primary"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/></svg>
            </div>
            <h3 class="font-heading text-base font-semibold text-text-primary">Безопасность данных</h3>
            <p class="mt-2 text-sm text-text-secondary">
              Ваши данные защищены. Доступ только к вашим объектам.
            </p>
          </div>

          <div class="rounded-xl border border-border bg-surface p-6 text-center">
            <div class="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-full bg-primary-50">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-primary"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><line x1="3" y1="9" x2="21" y2="9"/><line x1="9" y1="21" x2="9" y2="9"/></svg>
            </div>
            <h3 class="font-heading text-base font-semibold text-text-primary">Удобное управление</h3>
            <p class="mt-2 text-sm text-text-secondary">
              Статусы, цены, площади — вся информация в удобном формате.
            </p>
          </div>
        </div>
      </div>
    </section>

    <HomeFooter />
  </div>
</template>
