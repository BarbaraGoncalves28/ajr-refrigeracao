
import {
  createContext,
  useCallback,
  useMemo,
  type ReactNode,
} from 'react'
import {
  useMutation,
  useQuery,
  useQueryClient,
} from '@tanstack/react-query'

import {
  getAuthenticatedUser,
  login,
  logout,
} from '../services/auth-service'

import type {
  AuthenticatedUser,
  LoginRequest,
} from '../types/auth'


const AUTH_QUERY_KEY = ['auth', 'me'] as const


interface AuthContextValue {
  user: AuthenticatedUser | null
  isAuthenticated: boolean
  isLoading: boolean
  isSigningIn: boolean
  isSigningOut: boolean
  signIn: (credentials: LoginRequest) => Promise<void>
  signOut: () => Promise<void>
  refreshSession: () => Promise<void>
}


export const AuthContext = createContext<AuthContextValue | undefined>(
  undefined,
)


interface AuthProviderProps {
  children: ReactNode
}


export function AuthProvider({ children }: AuthProviderProps) {
  const queryClient = useQueryClient()

  const {
    data: user,
    isPending,
  } = useQuery({
    queryKey: AUTH_QUERY_KEY,
    queryFn: getAuthenticatedUser,
    retry: false,
    refetchOnWindowFocus: true,
  })

  const loginMutation = useMutation({
    mutationFn: async (credentials: LoginRequest) => {
      await login(credentials)
      return getAuthenticatedUser()
    },

    onSuccess: (authenticatedUser) => {
      queryClient.setQueryData(
        AUTH_QUERY_KEY,
        authenticatedUser,
      )
    },
  })

  const logoutMutation = useMutation({
    mutationFn: logout,

    onSuccess: () => {
      queryClient.setQueryData(AUTH_QUERY_KEY, null)
      queryClient.removeQueries({
        predicate: (query) => query.queryKey[0] !== 'auth',
      })
    },
  })

  const signIn = useCallback(
    async (credentials: LoginRequest) => {
      await loginMutation.mutateAsync(credentials)
    },
    [loginMutation],
  )

  const signOut = useCallback(async () => {
    await logoutMutation.mutateAsync()
  }, [logoutMutation])

  const refreshSession = useCallback(async () => {
    await queryClient.fetchQuery({
      queryKey: AUTH_QUERY_KEY,
      queryFn: getAuthenticatedUser,
      staleTime: 0,
    })
  }, [queryClient])

  const value = useMemo<AuthContextValue>(
    () => ({
      user: user ?? null,
      isAuthenticated: Boolean(user),
      isLoading: isPending,
      isSigningIn: loginMutation.isPending,
      isSigningOut: logoutMutation.isPending,
      signIn,
      signOut,
      refreshSession,
    }),
    [
      user,
      isPending,
      loginMutation.isPending,
      logoutMutation.isPending,
      signIn,
      signOut,
      refreshSession,
    ],
  )

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  )
}
