import { api } from '@/services/api'

export interface CustomerRegisterPayload {
  name: string
  phone: string
  whatsapp: string | null
  email: string
  password: string
}

export interface CustomerRegisterResponse {
  message: string
}

export const customerAuthService = {
  async register(
    payload: CustomerRegisterPayload,
  ): Promise<CustomerRegisterResponse> {
    const { data } = await api.post<CustomerRegisterResponse>(
      '/customer-auth/register',
      payload,
    )

    return data
  },
}