<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink } from 'vue-router'

type Variant = 'primary' | 'outline' | 'ghost' | 'danger'
type Size = 'sm' | 'md'

interface Props {
  variant?: Variant
  size?: Size
  to?: string
  href?: string
  disabled?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  variant: 'primary',
  size: 'md',
  disabled: false,
})

const tag = computed(() => {
  if (props.to) return RouterLink
  if (props.href) return 'a'
  return 'button'
})

const variantClasses: Record<Variant, string> = {
  primary:
    'bg-primary text-white hover:bg-primary-light active:bg-primary-dark',
  outline:
    'border border-border text-text-primary hover:bg-slate-50 active:bg-slate-100',
  ghost:
    'text-text-secondary hover:bg-slate-100 hover:text-text-primary',
  danger:
    'bg-red-600 text-white hover:bg-red-700 active:bg-red-800',
}

const sizeClasses: Record<Size, string> = {
  sm: 'px-3 py-1.5 text-sm',
  md: 'px-5 py-2.5 text-sm',
}

const classes = computed(() => [
  'inline-flex items-center justify-center gap-2 rounded-lg font-medium transition-colors duration-150 cursor-pointer',
  'focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-primary',
  variantClasses[props.variant],
  sizeClasses[props.size],
  props.disabled && 'pointer-events-none opacity-50',
])
</script>

<template>
  <component
    :is="tag"
    :to="to"
    :href="href"
    :disabled="disabled && !to && !href"
    :class="classes"
  >
    <slot />
  </component>
</template>
