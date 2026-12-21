import axios from 'axios'
import type { ApiError, ApiErrorResponse } from '../types/api'

export function normalizeApiError(error: unknown): ApiError {
  if (axios.isAxiosError<ApiErrorResponse>(error)) {
    const status = error.response?.status
    const data = error.response?.data

    if (Array.isArray(data?.detail)) {
      return {
        message: 'Verifique os campos informados.',
        status,
        errors: data.detail,
      }
    }

    return {
      message:
        data?.message ??
        (typeof data?.detail === 'string' ? data.detail : undefined) ??
        error.message ??
        'Não foi possível concluir a solicitação.',
      status,
    }
  }

  if (error instanceof Error) {
    return {
      message: error.message,
    }
  }

  return {
    message: 'Ocorreu um erro inesperado.',
  }
}