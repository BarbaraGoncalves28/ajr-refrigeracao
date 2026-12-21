
import { api } from '@/services/api'

import type {
  AuthenticatedUser,
  LoginRequest,
} from '../types/auth'


export async function login(
  credentials: LoginRequest,
): Promise<void> {
  await api.post('/auth/login', credentials)
}


export async function getAuthenticatedUser(): Promise<AuthenticatedUser> {
  const { data } = await api.get<AuthenticatedUser>('/auth/me')

  return data
}


export async function logout(): Promise<void> {
  await api.post('/auth/logout')
}
