import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'

import { customerAuthService } from '@/features/customer-auth/services/customer-auth-service'
import {
  customerRegisterSchema,
  type CustomerRegisterFormData,
} from '@/features/customer-auth/schemas/customer-register.schema'
import { normalizeApiError } from '@/shared/lib/api-error'

export function useRegisterForm() {
  const [submitError, setSubmitError] = useState<string | null>(null)
  const [successMessage, setSuccessMessage] = useState<string | null>(null)

  const form = useForm<CustomerRegisterFormData>({
    resolver: zodResolver(customerRegisterSchema),
    defaultValues: {
      name: '',
      phone: '',
      whatsapp: '',
      email: '',
      password: '',
      confirmPassword: '',
    },
  })

  async function onSubmit(values: CustomerRegisterFormData) {
    setSubmitError(null)
    setSuccessMessage(null)

    try {
      const response = await customerAuthService.register({
        name: values.name,
        phone: values.phone,
        whatsapp: values.whatsapp?.trim() || null,
        email: values.email,
        password: values.password,
      })

      setSuccessMessage(response.message)
      form.reset()
    } catch (error) {
      const apiError = normalizeApiError(error)

      setSubmitError(
        apiError.status === 409
          ? apiError.message
          : apiError.message || 'Não foi possível realizar seu cadastro.',
      )
    }
  }

  return {
    form,
    onSubmit: form.handleSubmit(onSubmit),
    submitError,
    successMessage,
    isSubmitting: form.formState.isSubmitting,
  }
}