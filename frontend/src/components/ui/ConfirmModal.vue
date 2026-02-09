<script setup lang="ts">
import { onMounted, onUnmounted, watch } from 'vue'
import BaseButton from '@/components/ui/BaseButton.vue'

interface Props {
  open: boolean
  title: string
  message: string
  confirmLabel?: string
  confirmVariant?: 'primary' | 'danger'
  loading?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  confirmLabel: 'Подтвердить',
  confirmVariant: 'primary',
  loading: false,
})

const emit = defineEmits<{
  confirm: []
  cancel: []
}>()

function onKeydown(e: KeyboardEvent) {
  if (e.key === 'Escape' && props.open && !props.loading) {
    emit('cancel')
  }
}

function onBackdropClick() {
  if (!props.loading) {
    emit('cancel')
  }
}

watch(
  () => props.open,
  (open) => {
    document.body.style.overflow = open ? 'hidden' : ''
  },
)

onMounted(() => {
  document.addEventListener('keydown', onKeydown)
})

onUnmounted(() => {
  document.removeEventListener('keydown', onKeydown)
  document.body.style.overflow = ''
})
</script>

<template>
  <Teleport to="body">
    <Transition
      enter-active-class="transition duration-150 ease-out"
      enter-from-class="opacity-0"
      enter-to-class="opacity-100"
      leave-active-class="transition duration-100 ease-in"
      leave-from-class="opacity-100"
      leave-to-class="opacity-0"
    >
      <div
        v-if="open"
        class="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
        @click.self="onBackdropClick"
      >
        <div
          class="w-full max-w-md rounded-xl border border-border bg-surface p-6 shadow-xl"
          role="dialog"
          aria-modal="true"
        >
          <h2 class="text-lg font-bold text-text-primary">{{ title }}</h2>
          <p class="mt-2 text-sm text-text-secondary">{{ message }}</p>

          <div class="mt-6 flex justify-end gap-3">
            <BaseButton variant="ghost" size="sm" :disabled="loading" @click="emit('cancel')">
              Отмена
            </BaseButton>
            <BaseButton
              :variant="confirmVariant"
              size="sm"
              :disabled="loading"
              @click="emit('confirm')"
            >
              <svg v-if="loading" class="h-4 w-4 animate-spin" viewBox="0 0 24 24" fill="none">
                <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" class="opacity-25" />
                <path d="M4 12a8 8 0 018-8" stroke="currentColor" stroke-width="4" stroke-linecap="round" class="opacity-75" />
              </svg>
              {{ confirmLabel }}
            </BaseButton>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>
