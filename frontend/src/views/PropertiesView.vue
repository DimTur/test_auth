<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { isAxiosError } from 'axios'
import { Plus, Pencil, Trash2 } from 'lucide-vue-next'
import { usePropertiesStore } from '@/stores/properties'
import BaseButton from '@/components/ui/BaseButton.vue'
import ConfirmModal from '@/components/ui/ConfirmModal.vue'
import PropertyFormModal from '@/components/properties/PropertyFormModal.vue'
import type { Property, PropertyType, PropertyStatus } from '@/types/properties'
import type { ApiErrorResponse } from '@/types/api'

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

const statusColors: Record<PropertyStatus, string> = {
  active: 'bg-green-100 text-green-800',
  sold: 'bg-gray-100 text-gray-800',
  rented: 'bg-blue-100 text-blue-800',
}

const showFormModal = ref(false)
const editingProperty = ref<Property | null>(null)
const showDeleteModal = ref(false)
const deletingProperty = ref<Property | null>(null)
const deleting = ref(false)
const generalError = ref('')

function formatPrice(price: string): string {
  const num = parseFloat(price)
  return new Intl.NumberFormat('ru-RU', { style: 'currency', currency: 'RUB', maximumFractionDigits: 0 }).format(num)
}

function changePage(page: number) {
  propertiesStore.fetchMyProperties(page)
}

const totalPages = () => Math.ceil(propertiesStore.totalCount / 20)

function openCreateModal() {
  editingProperty.value = null
  showFormModal.value = true
}

function openEditModal(property: Property) {
  editingProperty.value = property
  showFormModal.value = true
}

function onFormSaved() {
  showFormModal.value = false
  editingProperty.value = null
}

function onFormCancel() {
  showFormModal.value = false
  editingProperty.value = null
}

function openDeleteModal(property: Property) {
  deletingProperty.value = property
  showDeleteModal.value = true
}

async function confirmDelete() {
  if (!deletingProperty.value) return
  deleting.value = true
  generalError.value = ''
  try {
    await propertiesStore.removeProperty(deletingProperty.value.id)
    showDeleteModal.value = false
    deletingProperty.value = null
  } catch (err) {
    showDeleteModal.value = false
    if (isAxiosError(err) && err.response?.data) {
      const apiErr = err.response.data as ApiErrorResponse
      generalError.value = apiErr.message || 'Не удалось удалить объект'
    } else {
      generalError.value = 'Не удалось удалить объект'
    }
  } finally {
    deleting.value = false
  }
}

function cancelDelete() {
  showDeleteModal.value = false
  deletingProperty.value = null
}

onMounted(() => {
  propertiesStore.fetchMyProperties(1)
})
</script>

<template>
  <div>
    <div class="flex items-center justify-between">
      <h1 class="text-2xl font-bold text-text-primary">Моя недвижимость</h1>
      <BaseButton variant="primary" size="sm" @click="openCreateModal">
        <Plus class="h-4 w-4" />
        Добавить объект
      </BaseButton>
    </div>

    <div v-if="generalError" class="mt-4 rounded-md bg-red-50 p-3 text-sm text-red-700">
      {{ generalError }}
    </div>

    <div v-if="propertiesStore.isLoading && !propertiesStore.properties.length" class="mt-6 text-sm text-text-secondary">
      Загрузка...
    </div>

    <div v-else-if="!propertiesStore.properties.length" class="mt-6 rounded-lg border border-border bg-surface p-8 text-center">
      <p class="text-sm text-text-secondary">У вас пока нет объектов недвижимости.</p>
      <BaseButton variant="primary" size="sm" class="mt-4" @click="openCreateModal">
        <Plus class="h-4 w-4" />
        Добавить объект
      </BaseButton>
    </div>

    <template v-else>
      <div class="mt-6 grid gap-4 sm:grid-cols-2">
        <div
          v-for="prop in propertiesStore.properties"
          :key="prop.id"
          class="rounded-lg border border-border bg-surface p-4 transition-colors hover:border-primary/30"
        >
          <div class="flex items-start justify-between gap-2">
            <div class="min-w-0 flex-1">
              <h3 class="truncate text-sm font-semibold text-text-primary">{{ prop.title }}</h3>
              <p class="mt-0.5 text-xs text-text-secondary">
                {{ propertyTypeLabels[prop.property_type] }} &middot; {{ prop.address }}
              </p>
            </div>
            <div class="flex shrink-0 gap-1">
              <button
                type="button"
                class="rounded p-1 text-text-secondary transition-colors hover:bg-primary-50 hover:text-primary"
                title="Редактировать"
                @click="openEditModal(prop)"
              >
                <Pencil class="h-4 w-4" />
              </button>
              <button
                type="button"
                class="rounded p-1 text-text-secondary transition-colors hover:bg-red-50 hover:text-red-600"
                title="Удалить"
                @click="openDeleteModal(prop)"
              >
                <Trash2 class="h-4 w-4" />
              </button>
            </div>
          </div>

          <dl class="mt-3 grid grid-cols-3 gap-x-4 gap-y-2 border-t border-border pt-3">
            <div>
              <dt class="text-xs text-text-secondary">Площадь</dt>
              <dd class="text-sm text-text-primary">{{ prop.area }} м²</dd>
            </div>
            <div>
              <dt class="text-xs text-text-secondary">Комнаты</dt>
              <dd class="text-sm text-text-primary">{{ prop.rooms ?? '—' }}</dd>
            </div>
            <div>
              <dt class="text-xs text-text-secondary">Цена</dt>
              <dd class="text-sm font-medium text-text-primary">{{ formatPrice(prop.price) }}</dd>
            </div>
          </dl>

          <div class="mt-3">
            <span
              class="inline-block rounded-full px-2.5 py-0.5 text-xs font-medium"
              :class="statusColors[prop.status]"
            >
              {{ statusLabels[prop.status] }}
            </span>
          </div>
        </div>
      </div>

      <div v-if="totalPages() > 1" class="mt-6 flex items-center justify-center gap-2">
        <button
          v-for="page in totalPages()"
          :key="page"
          class="flex h-8 w-8 items-center justify-center rounded-lg text-sm font-medium transition-colors"
          :class="
            page === propertiesStore.currentPage
              ? 'bg-primary text-white'
              : 'text-text-secondary hover:bg-slate-100 hover:text-text-primary'
          "
          :disabled="propertiesStore.isLoading"
          @click="changePage(page)"
        >
          {{ page }}
        </button>
      </div>
    </template>

    <PropertyFormModal
      :open="showFormModal"
      :property="editingProperty"
      @saved="onFormSaved"
      @cancel="onFormCancel"
    />

    <ConfirmModal
      :open="showDeleteModal"
      title="Удаление объекта"
      :message="`Вы уверены, что хотите удалить объект «${deletingProperty?.title || ''}»?`"
      confirm-label="Удалить"
      confirm-variant="danger"
      :loading="deleting"
      @confirm="confirmDelete"
      @cancel="cancelDelete"
    />
  </div>
</template>
