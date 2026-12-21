
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'

import { useAuth } from '@/features/auth/hooks/use-auth'
import { loginSchema, type LoginFormData } from '@/features/auth/schemas/login.schema'
import { normalizeApiError } from '@/shared/lib/api-error'
import { ROUTES } from '@/routes/config/routes'

export function useLoginForm() {
  const navigate = useNavigate()
  const { signIn, isSigningIn } = useAuth()
  const [submitError, setSubmitError] = useState<string | null>(null)

  const form = useForm<LoginFormData>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      email: '',
      password: '',
    },
  })

  async function onSubmit(values: LoginFormData) {
    setSubmitError(null)

    try {
      await signIn({
        email: values.email,
        password: values.password,
      })

      navigate(ROUTES.dashboard, { replace: true })
    } catch (error) {
      const apiError = normalizeApiError(error)

      setSubmitError(
        apiError.status === 401
          ? 'E-mail ou senha incorretos.'
          : apiError.message,
      )
    }
  }

  return {
    form,
    onSubmit: form.handleSubmit(onSubmit),
    submitError,
    isSubmitting: isSigningIn,
  }
}
