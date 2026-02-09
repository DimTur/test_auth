<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'

interface Props {
  inline?: boolean
}

withDefaults(defineProps<Props>(), { inline: false })

const model = defineModel<string>({ default: '' })

const open = ref(false)
const query = ref('')
const wrapperRef = ref<HTMLElement | null>(null)
const inputRef = ref<HTMLInputElement | null>(null)
const highlightIndex = ref(-1)

const cities = [
  'Москва', 'Санкт-Петербург', 'Новосибирск', 'Екатеринбург', 'Казань',
  'Нижний Новгород', 'Челябинск', 'Самара', 'Омск', 'Ростов-на-Дону',
  'Уфа', 'Красноярск', 'Воронеж', 'Пермь', 'Волгоград',
  'Краснодар', 'Тюмень', 'Саратов', 'Тольятти', 'Ижевск',
  'Барнаул', 'Иркутск', 'Хабаровск', 'Ярославль', 'Владивосток',
  'Махачкала', 'Томск', 'Оренбург', 'Кемерово', 'Рязань',
]

const filtered = computed(() => {
  if (!query.value) return cities
  const q = query.value.toLowerCase()
  return cities.filter((c) => c.toLowerCase().includes(q))
})

function openDropdown() {
  query.value = ''
  open.value = true
  highlightIndex.value = -1
  nextTick(() => inputRef.value?.focus())
}

function selectCity(city: string) {
  model.value = city
  open.value = false
}

function onKeydown(e: KeyboardEvent) {
  if (e.key === 'ArrowDown') {
    e.preventDefault()
    highlightIndex.value = Math.min(highlightIndex.value + 1, filtered.value.length - 1)
  } else if (e.key === 'ArrowUp') {
    e.preventDefault()
    highlightIndex.value = Math.max(highlightIndex.value - 1, 0)
  } else if (e.key === 'Enter') {
    e.preventDefault()
    const city = filtered.value[highlightIndex.value]
    if (city) selectCity(city)
  } else if (e.key === 'Escape') {
    open.value = false
  }
}

function onClickOutside(e: MouseEvent) {
  if (wrapperRef.value && !wrapperRef.value.contains(e.target as Node)) {
    open.value = false
  }
}

onMounted(() => document.addEventListener('mousedown', onClickOutside))
onUnmounted(() => document.removeEventListener('mousedown', onClickOutside))
</script>

<template>
  <div ref="wrapperRef" class="relative" :class="inline && 'h-full'">
    <button
      type="button"
      class="flex w-full items-center gap-2 text-sm transition-colors outline-none"
      :class="[
        model ? 'text-text-primary' : 'text-text-secondary',
        inline ? 'h-full bg-transparent px-3' : 'rounded-lg border border-border bg-surface px-3 py-2.5 focus:border-primary focus:ring-1 focus:ring-primary',
      ]"
      @click="openDropdown"
    >
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>
      {{ model || 'Город' }}
    </button>

    <Transition name="dropdown">
      <div
        v-if="open"
        class="absolute left-0 top-full z-50 mt-1 w-full rounded-xl border border-border bg-surface shadow-xl"
      >
        <div class="border-b border-border p-2">
          <input
            ref="inputRef"
            v-model="query"
            type="text"
            class="w-full rounded-md border border-border bg-surface px-3 py-2 text-sm text-text-primary placeholder:text-text-secondary focus:border-primary focus:ring-1 focus:ring-primary focus:outline-none"
            placeholder="Введите город..."
            @keydown="onKeydown"
          >
        </div>
        <ul class="max-h-48 overflow-y-auto py-1">
          <li
            v-for="(city, i) in filtered"
            :key="city"
            class="cursor-pointer px-3 py-2 text-sm transition-colors"
            :class="i === highlightIndex ? 'bg-primary-50 text-primary' : 'text-text-primary hover:bg-primary-50'"
            @click="selectCity(city)"
            @mouseenter="highlightIndex = i"
          >
            {{ city }}
          </li>
          <li v-if="!filtered.length" class="px-3 py-2 text-sm text-text-secondary">
            Ничего не найдено
          </li>
        </ul>
      </div>
    </Transition>
  </div>
</template>

<style scoped>
.dropdown-enter-active,
.dropdown-leave-active {
  transition: opacity 150ms ease, transform 150ms ease;
}
.dropdown-enter-from,
.dropdown-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}
</style>
