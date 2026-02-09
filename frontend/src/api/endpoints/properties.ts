import client from '@/api/client'
import type { ApiSuccessResponse, PaginatedResponse } from '@/types/api'
import type { Property, PropertyDetail, PropertyWriteRequest } from '@/types/properties'

export function getMyProperties(page = 1) {
  return client.get<PaginatedResponse<Property>>('/properties/', {
    params: { page },
  })
}

export function getProperty(id: string) {
  return client.get<ApiSuccessResponse<PropertyDetail>>(`/properties/${id}/`)
}

export function createProperty(payload: PropertyWriteRequest) {
  return client.post<ApiSuccessResponse<PropertyDetail>>('/properties/', payload)
}

export function updateProperty(id: string, payload: Partial<PropertyWriteRequest>) {
  return client.patch<ApiSuccessResponse<PropertyDetail>>(`/properties/${id}/`, payload)
}

export function deleteProperty(id: string) {
  return client.delete<void>(`/properties/${id}/`)
}
