
export interface LoginRequest {
  email: string
  password: string
}

export interface AuthenticatedUser {
  id: string
  full_name: string
  email: string
}
