
import { LockKeyhole } from 'lucide-react'

import { Button } from '@/shared/components/ui'

import { LoginHeading } from './components/login-heading'
import { LoginFields } from './components/login-fields'
import { useLoginForm } from './hooks/use-login-form'

import './styles/login-form.css'

export function LoginForm() {
  const {
    form,
    onSubmit,
    submitError,
    isSubmitting,
  } = useLoginForm()

  return (
    <section className="login-form">
      <LoginHeading />

      <form onSubmit={onSubmit} noValidate>
        <LoginFields
          register={form.register}
          errors={form.formState.errors}
        />

        {submitError && (
          <div
            className="login-form__feedback"
            role="alert"
            aria-live="polite"
          >
            {submitError}
          </div>
        )}

        <div className="login-form__submit">
          <Button
            type="submit"
            variant="primary"
            size="lg"
            fullWidth
            loading={isSubmitting}
            disabled={isSubmitting}
          >
            Acessar painel
          </Button>
        </div>
      </form>

      <div className="login-form__security-note">
        <LockKeyhole size={15} />
        <span>Acesso exclusivo à equipe autorizada.</span>
      </div>
    </section>
  )
}
