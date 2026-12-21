
import { Navigate, Outlet } from 'react-router-dom'

import { useAuth } from '@/features/auth/hooks/use-auth'
import { ROUTES } from '../config/routes'


export function PublicOnlyRoute() {
  const { isAuthenticated, isLoading } = useAuth()

  if (isLoading) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-background">
        <div
          className="h-9 w-9 animate-spin rounded-full border-4 border-primary-100 border-t-primary-700"
          role="status"
          aria-label="Verificando autenticação"
        />
      </main>
    )
  }

  if (isAuthenticated) {
    return <Navigate to={ROUTES.dashboard} replace />
  }

  return <Outlet />
}
