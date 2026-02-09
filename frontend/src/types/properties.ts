export type PropertyType = 'apartment' | 'house' | 'land' | 'commercial'

export type PropertyStatus = 'active' | 'sold' | 'rented'

export interface Property {
  id: string
  title: string
  property_type: PropertyType
  address: string
  area: string
  price: string
  rooms: number | null
  status: PropertyStatus
  created_at: string
}

export interface PropertyDetail extends Property {
  description: string
  owner: {
    id: string
    email: string
    display_name: string
  }
  updated_at: string
}

export interface PropertyWriteRequest {
  title: string
  description?: string
  property_type: PropertyType
  address: string
  area: string
  price: string
  rooms?: number | null
  status?: PropertyStatus
}
