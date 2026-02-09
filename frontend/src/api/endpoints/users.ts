import client from '@/api/client'
import type { ApiSuccessResponse } from '@/types/api'
import type { UserProfile, UserUpdateRequest } from '@/types/auth'

export function getProfile() {
  return client.get<ApiSuccessResponse<UserProfile>>('/users/me/')
}

export function updateProfile(payload: UserUpdateRequest) {
  return client.patch<ApiSuccessResponse<UserProfile>>('/users/me/', payload)
}

export function deleteAccount() {
  return client.delete<ApiSuccessResponse<null>>('/users/me/')
}
