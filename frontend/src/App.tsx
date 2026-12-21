
import { AuthProvider } from '@/features/auth/providers/auth-provider'
import { RouterProvider } from '@/providers/router'
import { AppRoutes } from '@/routes'


function App() {
  return (
    <RouterProvider>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </RouterProvider>
  )
}


export default App
