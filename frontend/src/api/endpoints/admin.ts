import client from '@/api/client'
import type { ApiSuccessResponse, PaginatedResponse } from '@/types/api'
import type { AdminUser, Role } from '@/types/admin'

export function getUsers(page = 1) {
  return client.get<PaginatedResponse<AdminUser>>('/admin/users/', {
    params: { page },
  })
}

export function getRoles() {
  return client.get<ApiSuccessResponse<Role[]>>('/admin/roles/')
}

export function updateUserRoles(userId: string, roles: string[]) {
  return client.patch<ApiSuccessResponse<{ roles: string[] }>>(`/admin/users/${userId}/roles/`, {
    roles,
  })
}
