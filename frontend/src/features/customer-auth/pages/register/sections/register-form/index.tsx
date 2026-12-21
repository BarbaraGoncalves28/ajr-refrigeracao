import { BrandPanel } from '@/features/auth/pages/login/sections/brand-panel'
import { RegisterForm } from './sections/register-form'

import '@/features/auth/pages/login/styles/login-page.css'

export function RegisterPage() {
  return (
    <main className="login-page">
      <div className="login-page__layout">
        <div className="login-page__brand">
          <BrandPanel audience="customer" />
        </div>

        <div className="login-page__content">
          <div className="login-page__form-container">
            <RegisterForm />
          </div>

          <footer className="login-page__footer">
            © {new Date().getFullYear()} AJR Refrigeração. Todos os direitos
            reservados.
          </footer>
        </div>
      </div>
    </main>
  )
}