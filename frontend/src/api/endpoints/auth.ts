import client from '@/api/client'
import type { ApiSuccessResponse } from '@/types/api'
import type { AuthResponse, LoginRequest, RegisterRequest, RefreshResponse } from '@/types/auth'

export function login(payload: LoginRequest) {
  return client.post<ApiSuccessResponse<AuthResponse>>('/auth/login/', payload)
}

export function register(payload: RegisterRequest) {
  return client.post<ApiSuccessResponse<AuthResponse>>('/auth/register/', payload)
}

export function refreshToken() {
  return client.post<ApiSuccessResponse<RefreshResponse>>('/auth/refresh/')
}

export function logout() {
  return client.post<ApiSuccessResponse<null>>('/auth/logout/')
}
