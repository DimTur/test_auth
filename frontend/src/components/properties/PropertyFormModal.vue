<script setup lang="ts">
import { ref, watch, onMounted, onUnmounted } from 'vue'
import { isAxiosError } from 'axios'
import BaseButton from '@/components/ui/BaseButton.vue'
import { usePropertiesStore } from '@/stores/properties'
import { getProperty } from '@/api/endpoints/properties'
import type { Property, PropertyType, PropertyStatus, PropertyWriteRequest } from '@/types/properties'
import type { ApiErrorResponse } from '@/types/api'

interface Props {
  open: boolean
  property: Property | null
}

const props = defineProps<Props>()

const emit = defineEmits<{
  saved: []
  cancel: []
}>()

const propertiesStore = usePropertiesStore()

const propertyTypeLabels: Record<PropertyType, string> = {
  apartment: 'Квартира',
  house: 'Дом',
  land: 'Участок',
  commercial: 'Коммерческая',
}

const statusLabels: Record<PropertyStatus, string> = {
  active: 'Активна',
  sold: 'Продана',
  rented: 'Сдана',
}

const propertyTypes: PropertyType[] = ['apartment', 'house', 'land', 'commercial']
const statuses: PropertyStatus[] = ['active', 'sold', 'rented']

const defaultForm = (): PropertyWriteRequest => ({
  title: '',
  description: '',
  property_type: 'apartment',
  address: '',
  area: '',
  price: '',
  rooms: null,
  status: 'active',
})

const form = ref<PropertyWriteRequest>(defaultForm())
const loading = ref(false)
const fetching = ref(false)
const errors = ref<Record<string, string[]>>({})
const generalError = ref('')

function resetForm() {
  form.value = defaultForm()
  errors.value = {}
  generalError.value = ''
}

async function loadPropertyDetails(propertyId: string) {
  fetching.value = true
  generalError.value = ''
  try {
    const { data } = await getProperty(propertyId)
    const detail = data.data
    form.value = {
      title: detail.title,
      description: detail.description || '',
      property_type: detail.property_type,
      address: detail.address,
      area: detail.area,
      price: detail.price,
      rooms: detail.rooms,
      status: detail.status,
    }
  } catch {
    generalError.value = 'Не удалось загрузить данные объекта'
  } finally {
    fetching.value = false
  }
}

watch(
  () => props.open,
  async (open) => {
    document.body.style.overflow = open ? 'hidden' : ''
    if (open) {
      errors.value = {}
      generalError.value = ''
      if (props.property) {
        await loadPropertyDetails(props.property.id)
      } else {
        resetForm()
      }
    }
  },
)

async function handleSubmit() {
  loading.value = true
  errors.value = {}
  generalError.value = ''

  try {
    if (props.property) {
      await propertiesStore.editProperty(props.property.id, form.value)
    } else {
      await propertiesStore.addProperty(form.value)
    }
    emit('saved')
  } catch (err) {
    if (isAxiosError(err) && err.response?.data) {
      const apiErr = err.response.data as ApiErrorResponse
      if (apiErr.errors) errors.value = apiErr.errors
      generalError.value = apiErr.message || 'Не удалось сохранить объект'
    } else {
      generalError.value = 'Не удалось сохранить объект'
    }
  } finally {
    loading.value = false
  }
}

function onKeydown(e: KeyboardEvent) {
  if (e.key === 'Escape' && props.open && !loading.value) {
    emit('cancel')
  }
}

function onBackdropClick() {
  if (!loading.value && !fetching.value) {
    emit('cancel')
  }
}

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
          class="max-h-[90vh] w-full max-w-lg overflow-y-auto rounded-xl border border-border bg-surface p-6 shadow-xl"
          role="dialog"
          aria-modal="true"
        >
          <h2 class="text-lg font-bold text-text-primary">
            {{ property ? 'Редактировать объект' : 'Добавить объект' }}
          </h2>

          <div v-if="fetching" class="mt-4 text-sm text-text-secondary">Загрузка...</div>

          <template v-else>
            <div v-if="generalError" class="mt-4 rounded-md bg-red-50 p-3 text-sm text-red-700">
              {{ generalError }}
            </div>

            <form class="mt-4 space-y-4" @submit.prevent="handleSubmit">
              <div>
                <label for="prop-title" class="mb-1 block text-sm font-medium text-text-primary">
                  Название <span class="text-red-500">*</span>
                </label>
                <input
                  id="prop-title"
                  v-model="form.title"
                  type="text"
                  required
                  class="w-full rounded-lg border border-border px-3 py-2 text-sm transition-colors focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
                />
                <p v-if="errors.title" class="mt-1 text-xs text-red-600">{{ errors.title[0] }}</p>
              </div>

              <div>
                <label for="prop-type" class="mb-1 block text-sm font-medium text-text-primary">
                  Тип недвижимости
                </label>
                <select
                  id="prop-type"
                  v-model="form.property_type"
                  class="w-full rounded-lg border border-border px-3 py-2 text-sm transition-colors focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
                >
                  <option v-for="pt in propertyTypes" :key="pt" :value="pt">
                    {{ propertyTypeLabels[pt] }}
                  </option>
                </select>
                <p v-if="errors.property_type" class="mt-1 text-xs text-red-600">{{ errors.property_type[0] }}</p>
              </div>

              <div>
                <label for="prop-address" class="mb-1 block text-sm font-medium text-text-primary">
                  Адрес <span class="text-red-500">*</span>
                </label>
                <input
                  id="prop-address"
                  v-model="form.address"
                  type="text"
                  required
                  class="w-full rounded-lg border border-border px-3 py-2 text-sm transition-colors focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
                />
                <p v-if="errors.address" class="mt-1 text-xs text-red-600">{{ errors.address[0] }}</p>
              </div>

              <div class="grid grid-cols-2 gap-4">
                <div>
                  <label for="prop-area" class="mb-1 block text-sm font-medium text-text-primary">
                    Площадь (м²) <span class="text-red-500">*</span>
                  </label>
                  <input
                    id="prop-area"
                    v-model="form.area"
                    type="number"
                    step="0.01"
                    min="0"
                    required
                    class="w-full rounded-lg border border-border px-3 py-2 text-sm transition-colors focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
                  />
                  <p v-if="errors.area" class="mt-1 text-xs text-red-600">{{ errors.area[0] }}</p>
                </div>

                <div>
                  <label for="prop-rooms" class="mb-1 block text-sm font-medium text-text-primary">
                    Комнаты
                  </label>
                  <input
                    id="prop-rooms"
                    v-model.number="form.rooms"
                    type="number"
                    min="0"
                    class="w-full rounded-lg border border-border px-3 py-2 text-sm transition-colors focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
                  />
                  <p v-if="errors.rooms" class="mt-1 text-xs text-red-600">{{ errors.rooms[0] }}</p>
                </div>
              </div>

              <div>
                <label for="prop-price" class="mb-1 block text-sm font-medium text-text-primary">
                  Цена (руб.) <span class="text-red-500">*</span>
                </label>
                <input
                  id="prop-price"
                  v-model="form.price"
                  type="number"
                  step="0.01"
                  min="0"
                  required
                  class="w-full rounded-lg border border-border px-3 py-2 text-sm transition-colors focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
                />
                <p v-if="errors.price" class="mt-1 text-xs text-red-600">{{ errors.price[0] }}</p>
              </div>

              <div>
                <label for="prop-status" class="mb-1 block text-sm font-medium text-text-primary">
                  Статус
                </label>
                <select
                  id="prop-status"
                  v-model="form.status"
                  class="w-full rounded-lg border border-border px-3 py-2 text-sm transition-colors focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
                >
                  <option v-for="s in statuses" :key="s" :value="s">
                    {{ statusLabels[s] }}
                  </option>
                </select>
                <p v-if="errors.status" class="mt-1 text-xs text-red-600">{{ errors.status[0] }}</p>
              </div>

              <div>
                <label for="prop-description" class="mb-1 block text-sm font-medium text-text-primary">
                  Описание
                </label>
                <textarea
                  id="prop-description"
                  v-model="form.description"
                  rows="3"
                  class="w-full rounded-lg border border-border px-3 py-2 text-sm transition-colors focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
                />
                <p v-if="errors.description" class="mt-1 text-xs text-red-600">{{ errors.description[0] }}</p>
              </div>

              <div class="mt-6 flex justify-end gap-3">
                <BaseButton variant="ghost" size="sm" type="button" :disabled="loading" @click="emit('cancel')">
                  Отмена
                </BaseButton>
                <BaseButton variant="primary" size="sm" :disabled="loading">
                  <svg v-if="loading" class="h-4 w-4 animate-spin" viewBox="0 0 24 24" fill="none">
                    <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4" class="opacity-25" />
                    <path d="M4 12a8 8 0 018-8" stroke="currentColor" stroke-width="4" stroke-linecap="round" class="opacity-75" />
                  </svg>
                  {{ property ? 'Сохранить' : 'Добавить' }}
                </BaseButton>
              </div>
            </form>
          </template>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>
