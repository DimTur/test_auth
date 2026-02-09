<script setup lang="ts">
import { useScrollCarousel } from '@/composables/useScrollCarousel'

interface Props {
  title: string
  scrollAmount?: number
}

const props = withDefaults(defineProps<Props>(), {
  scrollAmount: 320,
})

const {
  containerRef,
  canScrollLeft,
  canScrollRight,
  scrollLeft,
  scrollRight,
  onScroll,
} = useScrollCarousel(props.scrollAmount)
</script>

<template>
  <section class="py-12">
    <div class="mx-auto max-w-6xl px-4">
      <div class="mb-6 flex items-center justify-between">
        <h2 class="font-heading text-2xl font-semibold">{{ title }}</h2>
        <div class="flex gap-2">
          <button
            :disabled="!canScrollLeft"
            class="flex h-9 w-9 items-center justify-center rounded-full border border-border bg-surface transition-colors hover:bg-primary-50 disabled:opacity-30 disabled:cursor-not-allowed"
            aria-label="Прокрутить влево"
            @click="scrollLeft"
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 18l-6-6 6-6"/></svg>
          </button>
          <button
            :disabled="!canScrollRight"
            class="flex h-9 w-9 items-center justify-center rounded-full border border-border bg-surface transition-colors hover:bg-primary-50 disabled:opacity-30 disabled:cursor-not-allowed"
            aria-label="Прокрутить вправо"
            @click="scrollRight"
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18l6-6-6-6"/></svg>
          </button>
        </div>
      </div>

      <div class="carousel-wrapper relative">
        <div
          v-if="canScrollLeft"
          class="pointer-events-none absolute left-0 top-0 z-10 h-full w-16 bg-gradient-to-r from-bg to-transparent"
        />
        <div
          v-if="canScrollRight"
          class="pointer-events-none absolute right-0 top-0 z-10 h-full w-16 bg-gradient-to-l from-bg to-transparent"
        />

        <div
          ref="containerRef"
          class="carousel-scroll flex gap-4 overflow-x-auto scroll-smooth snap-x snap-mandatory pb-2"
          @scroll="onScroll"
        >
          <slot />
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.carousel-scroll::-webkit-scrollbar {
  display: none;
}
.carousel-scroll {
  -ms-overflow-style: none;
  scrollbar-width: none;
}
</style>
