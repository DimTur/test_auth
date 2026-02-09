export interface AdminUser {
  id: string
  email: string
  first_name: string
  last_name: string
  display_name: string
  is_active: boolean
  roles: string[]
  created_at: string
}

export interface Role {
  id: string
  name: string
  codename: string
  description: string
}
