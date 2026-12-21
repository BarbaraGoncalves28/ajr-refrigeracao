
import { Navigate, Route, Routes } from 'react-router-dom'
import { RegisterPage } from '@/features/customer-auth/pages/register'
import { LoginPage } from '@/features/auth/pages/login'
import { ProtectedRoute } from './guards/protected-route'
import { PublicOnlyRoute } from './guards/public-only-route'
import { ROUTES } from './config/routes'

function DashboardPlaceholder() {
  return (
    <main className="flex min-h-screen items-center justify-center bg-background px-4">
      <div className="text-center">
        <h1 className="text-2xl font-bold text-primary-900">
          AJR Refrigeração
        </h1>

        <p className="mt-2 text-sm text-text-secondary">
          Autenticação concluída. O painel administrativo
          será desenvolvido na próxima etapa.
        </p>
      </div>
    </main>
  )
}

function NotFoundPage() {
  return (
    <main className="flex min-h-screen items-center justify-center bg-background px-4">
      <div className="text-center">
        <h1 className="text-2xl font-bold text-primary-900">
          Página não encontrada
        </h1>

        <p className="mt-2 text-sm text-text-secondary">
          O endereço acessado não existe.
        </p>
      </div>
    </main>
  )
}

export function AppRoutes() {
  return (
    <Routes>
      <Route path={ROUTES.customerRegister} element={<RegisterPage />} />
      <Route element={<PublicOnlyRoute />}>
        <Route
          path={ROUTES.login}
          element={<LoginPage />}
        />
      </Route>

      <Route element={<ProtectedRoute />}>
        <Route
          path={ROUTES.dashboard}
          element={<DashboardPlaceholder />}
        />
      </Route>

      <Route
        path={ROUTES.home}
        element={
          <Navigate to={ROUTES.dashboard} replace />
        }
      />

      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  )
}