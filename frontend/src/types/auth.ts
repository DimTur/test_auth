export interface User {
  id: string
  email: string
  first_name: string
  last_name: string
  avatar_url: string
  display_name: string
  roles: string[]
}

export interface UserProfile extends User {
  phone: string
  email_verified: boolean
  roles: string[]
  created_at: string
}

export interface LoginRequest {
  email: string
  password: string
}

export interface RegisterRequest {
  email: string
  password: string
  first_name?: string
  last_name?: string
}

export interface AuthResponse {
  access_token: string
  user: User
}

export interface RefreshResponse {
  access_token: string
}

export interface UserUpdateRequest {
  first_name?: string
  last_name?: string
  phone?: string
  avatar_url?: string
}
