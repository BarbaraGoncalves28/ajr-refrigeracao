export interface ApiErrorResponse {
  detail?: string | ValidationError[]
  message?: string
}

export interface ValidationError {
  loc: Array<string | number>
  msg: string
  type: string
}

export interface ApiError {
  message: string
  status?: number
  errors?: ValidationError[]
}