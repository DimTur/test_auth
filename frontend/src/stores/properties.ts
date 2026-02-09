import { ref } from 'vue'
import { defineStore } from 'pinia'
import { getMyProperties, createProperty, updateProperty, deleteProperty } from '@/api/endpoints/properties'
import type { Property, PropertyWriteRequest } from '@/types/properties'

export const usePropertiesStore = defineStore('properties', () => {
  const properties = ref<Property[]>([])
  const totalCount = ref(0)
  const currentPage = ref(1)
  const isLoading = ref(false)

  async function fetchMyProperties(page = 1): Promise<void> {
    isLoading.value = true
    try {
      const { data } = await getMyProperties(page)
      properties.value = data.results
      totalCount.value = data.count
      currentPage.value = page
    } finally {
      isLoading.value = false
    }
  }

  async function addProperty(payload: PropertyWriteRequest): Promise<void> {
    await createProperty(payload)
    await fetchMyProperties(currentPage.value)
  }

  async function editProperty(id: string, payload: Partial<PropertyWriteRequest>): Promise<void> {
    await updateProperty(id, payload)
    await fetchMyProperties(currentPage.value)
  }

  async function removeProperty(id: string): Promise<void> {
    await deleteProperty(id)
    await fetchMyProperties(currentPage.value)
    if (properties.value.length === 0 && currentPage.value > 1) {
      await fetchMyProperties(currentPage.value - 1)
    }
  }

  return { properties, totalCount, currentPage, isLoading, fetchMyProperties, addProperty, editProperty, removeProperty }
})
