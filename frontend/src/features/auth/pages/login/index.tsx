
import { BrandPanel } from './sections/brand-panel'
import { LoginForm } from './sections/login-form'

import './styles/login-page.css'

export function LoginPage() {
  return (
    <main className="login-page">
      <div className="login-page__layout">
        <div className="login-page__brand">
          <BrandPanel />
        </div>

        <div className="login-page__content">
          <div className="login-page__form-container">
            <LoginForm />
          </div>

          <footer className="login-page__footer">
            © {new Date().getFullYear()} AJR Refrigeração.
            Todos os direitos reservados.
          </footer>
        </div>
      </div>
    </main>
  )
}

export default LoginPage
