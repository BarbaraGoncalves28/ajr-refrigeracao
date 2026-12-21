
import type {
  FieldErrors,
  UseFormRegister,
} from 'react-hook-form'

import { Input } from '@/shared/components/ui'
import type { LoginFormData } from '@/features/auth/schemas/login.schema'

import { PasswordField } from './password-field'

interface LoginFieldsProps {
  register: UseFormRegister<LoginFormData>
  errors: FieldErrors<LoginFormData>
}

export function LoginFields({
  register,
  errors,
}: LoginFieldsProps) {
  return (
    <div className="login-form__fields">
      <Input
        {...register('email')}
        label="E-mail"
        type="email"
        placeholder="seuemail@exemplo.com"
        autoComplete="username"
        error={errors.email?.message}
      />

      <PasswordField
        registration={register('password')}
        error={errors.password?.message}
      />
    </div>
  )
}
