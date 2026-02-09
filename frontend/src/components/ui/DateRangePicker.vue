<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'

interface Props {
  startDate: string | null
  endDate: string | null
  inline?: boolean
}

const props = withDefaults(defineProps<Props>(), { inline: false })
const emit = defineEmits<{
  'update:startDate': [value: string | null]
  'update:endDate': [value: string | null]
}>()

const open = ref(false)
const pickerRef = ref<HTMLElement | null>(null)

const today = new Date()
today.setHours(0, 0, 0, 0)

const viewYear = ref(today.getFullYear())
const viewMonth = ref(today.getMonth())

const selecting = ref<'start' | 'end'>('start')
const hoveredDate = ref<string | null>(null)

const MONTH_NAMES = [
  'Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь',
  'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь',
]

const DAY_NAMES = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']

interface CalendarDay {
  date: string
  day: number
  currentMonth: boolean
}

function toDateStr(d: Date): string {
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}

function parseDate(s: string): Date {
  const parts = s.split('-').map(Number)
  return new Date(parts[0]!, parts[1]! - 1, parts[2]!)
}

function buildMonth(year: number, month: number): CalendarDay[] {
  const first = new Date(year, month, 1)
  let startDay = first.getDay() - 1
  if (startDay < 0) startDay = 6

  const daysInMonth = new Date(year, month + 1, 0).getDate()
  const daysInPrevMonth = new Date(year, month, 0).getDate()

  const days: CalendarDay[] = []

  for (let i = startDay - 1; i >= 0; i--) {
    const d = new Date(year, month - 1, daysInPrevMonth - i)
    days.push({ date: toDateStr(d), day: daysInPrevMonth - i, currentMonth: false })
  }

  for (let d = 1; d <= daysInMonth; d++) {
    const date = new Date(year, month, d)
    days.push({ date: toDateStr(date), day: d, currentMonth: true })
  }

  const remaining = 7 - (days.length % 7)
  if (remaining < 7) {
    for (let d = 1; d <= remaining; d++) {
      const date = new Date(year, month + 1, d)
      days.push({ date: toDateStr(date), day: d, currentMonth: false })
    }
  }

  return days
}

const leftDays = computed(() => buildMonth(viewYear.value, viewMonth.value))

const nextMonthIndex = computed(() => (viewMonth.value + 1) % 12)
const nextMonthYear = computed(() =>
  viewMonth.value === 11 ? viewYear.value + 1 : viewYear.value,
)

const rightDays = computed(() => buildMonth(nextMonthYear.value, nextMonthIndex.value))

function prevMonth() {
  if (viewMonth.value === 0) {
    viewMonth.value = 11
    viewYear.value--
  } else {
    viewMonth.value--
  }
}

function nextMonth() {
  if (viewMonth.value === 11) {
    viewMonth.value = 0
    viewYear.value++
  } else {
    viewMonth.value++
  }
}

function isPast(dateStr: string): boolean {
  return parseDate(dateStr) < today
}

function selectDate(dateStr: string) {
  if (isPast(dateStr)) return

  if (selecting.value === 'start') {
    emit('update:startDate', dateStr)
    emit('update:endDate', null)
    selecting.value = 'end'
  } else {
    if (props.startDate && dateStr < props.startDate) {
      emit('update:startDate', dateStr)
      emit('update:endDate', null)
      selecting.value = 'end'
    } else {
      emit('update:endDate', dateStr)
      selecting.value = 'start'
      open.value = false
    }
  }
}

function isInRange(dateStr: string): boolean {
  const start = props.startDate
  const end = props.endDate ?? (selecting.value === 'end' ? hoveredDate.value : null)
  if (!start || !end) return false
  const effectiveStart = start < end ? start : end
  const effectiveEnd = start < end ? end : start
  return dateStr > effectiveStart && dateStr < effectiveEnd
}

function isStart(dateStr: string): boolean {
  return dateStr === props.startDate
}

function isEnd(dateStr: string): boolean {
  if (props.endDate) return dateStr === props.endDate
  if (selecting.value === 'end' && hoveredDate.value && props.startDate) {
    return dateStr === hoveredDate.value && hoveredDate.value >= props.startDate
  }
  return false
}

function dayClasses(day: CalendarDay): (string | false)[] {
  return [
    !day.currentMonth && 'text-text-secondary/40',
    day.currentMonth && !isPast(day.date) && !isStart(day.date) && !isEnd(day.date) && 'text-text-primary hover:bg-primary-50',
    isPast(day.date) && 'cursor-not-allowed text-text-secondary/30',
    isStart(day.date) && 'rounded-l-full bg-primary text-white',
    isEnd(day.date) && 'rounded-r-full bg-primary text-white',
    isInRange(day.date) && !isStart(day.date) && !isEnd(day.date) && 'bg-primary-50',
  ]
}

const displayText = computed(() => {
  if (!props.startDate) return 'Выберите даты'
  const fmt = (s: string) => {
    const d = parseDate(s)
    return `${d.getDate()} ${MONTH_NAMES[d.getMonth()]!.slice(0, 3).toLowerCase()}.`
  }
  if (!props.endDate) return `${fmt(props.startDate)} — ...`
  return `${fmt(props.startDate)} — ${fmt(props.endDate)}`
})

function onClickOutside(e: MouseEvent) {
  if (pickerRef.value && !pickerRef.value.contains(e.target as Node)) {
    open.value = false
  }
}

function toggleOpen() {
  open.value = !open.value
  if (open.value && !props.startDate) {
    selecting.value = 'start'
  }
}

watch(open, (val) => {
  if (val) {
    if (props.startDate) {
      const d = parseDate(props.startDate)
      viewYear.value = d.getFullYear()
      viewMonth.value = d.getMonth()
    } else {
      viewYear.value = today.getFullYear()
      viewMonth.value = today.getMonth()
    }
  }
})

onMounted(() => document.addEventListener('mousedown', onClickOutside))
onUnmounted(() => document.removeEventListener('mousedown', onClickOutside))
</script>

<template>
  <div ref="pickerRef" class="relative" :class="inline && 'h-full'">
    <button
      type="button"
      class="flex w-full items-center gap-2 text-sm transition-colors outline-none"
      :class="[
        startDate ? 'text-text-primary' : 'text-text-secondary',
        inline ? 'h-full bg-transparent px-3' : 'rounded-lg border border-border bg-surface px-3 py-2.5 focus:border-primary focus:ring-1 focus:ring-primary',
      ]"
      @click="toggleOpen"
    >
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>
      {{ displayText }}
    </button>

    <Transition name="picker">
      <div
        v-if="open"
        class="absolute right-0 top-full z-50 mt-1 rounded-xl border border-border bg-surface p-4 shadow-xl"
      >
        <!-- Navigation -->
        <div class="mb-3 flex items-center justify-between">
          <button
            type="button"
            class="flex h-7 w-7 items-center justify-center rounded-md hover:bg-primary-50"
            @click="prevMonth"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 18l-6-6 6-6"/></svg>
          </button>

          <div class="flex gap-16 text-sm font-semibold text-text-primary">
            <span>{{ MONTH_NAMES[viewMonth] }} {{ viewYear }}</span>
            <span>{{ MONTH_NAMES[nextMonthIndex] }} {{ nextMonthYear }}</span>
          </div>

          <button
            type="button"
            class="flex h-7 w-7 items-center justify-center rounded-md hover:bg-primary-50"
            @click="nextMonth"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18l6-6-6-6"/></svg>
          </button>
        </div>

        <!-- Two-month grid -->
        <div class="flex gap-6">
          <!-- Left month -->
          <div class="w-56">
            <div class="mb-1 grid grid-cols-7 text-center">
              <span v-for="name in DAY_NAMES" :key="'l-' + name" class="py-1 text-xs font-medium text-text-secondary">{{ name }}</span>
            </div>
            <div class="grid grid-cols-7">
              <button
                v-for="day in leftDays"
                :key="day.date"
                type="button"
                class="relative h-8 text-center text-sm transition-colors"
                :class="dayClasses(day)"
                :disabled="isPast(day.date)"
                @click="selectDate(day.date)"
                @mouseenter="hoveredDate = day.date"
                @mouseleave="hoveredDate = null"
              >
                {{ day.day }}
              </button>
            </div>
          </div>

          <!-- Right month -->
          <div class="w-56">
            <div class="mb-1 grid grid-cols-7 text-center">
              <span v-for="name in DAY_NAMES" :key="'r-' + name" class="py-1 text-xs font-medium text-text-secondary">{{ name }}</span>
            </div>
            <div class="grid grid-cols-7">
              <button
                v-for="day in rightDays"
                :key="day.date"
                type="button"
                class="relative h-8 text-center text-sm transition-colors"
                :class="dayClasses(day)"
                :disabled="isPast(day.date)"
                @click="selectDate(day.date)"
                @mouseenter="hoveredDate = day.date"
                @mouseleave="hoveredDate = null"
              >
                {{ day.day }}
              </button>
            </div>
          </div>
        </div>

        <!-- Hint -->
        <p class="mt-3 text-center text-xs text-text-secondary">
          {{ selecting === 'start' ? 'Выберите дату заезда' : 'Выберите дату выезда' }}
        </p>
      </div>
    </Transition>
  </div>
</template>

<style scoped>
.picker-enter-active,
.picker-leave-active {
  transition: opacity 150ms ease, transform 150ms ease;
}
.picker-enter-from,
.picker-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}
</style>
