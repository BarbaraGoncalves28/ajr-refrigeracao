
import { useState } from 'react'
import { Eye, EyeOff } from 'lucide-react'
import type { UseFormRegisterReturn } from 'react-hook-form'

import { Input } from '@/shared/components/ui'

interface PasswordFieldProps {
  registration: UseFormRegisterReturn
  error?: string
}

export function PasswordField({
  registration,
  error,
}: PasswordFieldProps) {
  const [isVisible, setIsVisible] = useState(false)

  return (
    <div className="login-form__password">
      <div className="login-form__password-input">
        <Input
          {...registration}
          label="Senha"
          type={isVisible ? 'text' : 'password'}
          placeholder="Digite sua senha"
          autoComplete="current-password"
          error={error}
        />

        <button
          type="button"
          className="login-form__password-toggle"
          onClick={() => setIsVisible((current) => !current)}
          aria-label={isVisible ? 'Ocultar senha' : 'Mostrar senha'}
          aria-pressed={isVisible}
        >
          {isVisible ? (
            <EyeOff size={19} />
          ) : (
            <Eye size={19} />
          )}
        </button>
      </div>
    </div>
  )
}
