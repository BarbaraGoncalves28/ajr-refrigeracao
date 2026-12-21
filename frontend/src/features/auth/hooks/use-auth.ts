
import { useContext } from 'react'

import { AuthContext } from '../providers/auth-provider'


export function useAuth() {
  const context = useContext(AuthContext)

  if (!context) {
    throw new Error(
      'useAuth deve ser utilizado dentro de um AuthProvider.',
    )
  }

  return context
}
