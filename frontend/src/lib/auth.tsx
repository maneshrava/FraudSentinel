import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from 'react'
import { api } from './api'
type AuthUser = { id: string; email: string; role: string }
type AuthContextValue = { user: AuthUser | null; authRequired: boolean; loading: boolean; login: (email: string, password: string) => Promise<void>; logout: () => void }
const AuthContext = createContext<AuthContextValue | null>(null)
export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null)
  const [authRequired, setAuthRequired] = useState(false)
  const [loading, setLoading] = useState(true)
  useEffect(() => {
    const expire = () => setUser(null)
    window.addEventListener('fraud-auth-expired', expire)
    let active = true
    void api.authMe().then((result) => {
      if (!active) return
      setAuthRequired(result.auth_required)
      setUser(result.user ?? null)
      if (!result.authenticated) sessionStorage.removeItem('fraud_access_token')
    }).catch(() => {
      if (active) setAuthRequired(true)
    }).finally(() => { if (active) setLoading(false) })
    return () => { active = false; window.removeEventListener('fraud-auth-expired', expire) }
  }, [])
  const login = useCallback(async (email: string, password: string) => {
    const result = await api.login(email, password)
    sessionStorage.setItem('fraud_access_token', result.access_token)
    setUser(result.user)
    setAuthRequired(true)
  }, [])
  const logout = useCallback(() => {
    sessionStorage.removeItem('fraud_access_token')
    setUser(null)
  }, [])
  const value = useMemo(() => ({ user, authRequired, loading, login, logout }), [user, authRequired, loading, login, logout])
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
export function useAuth() {
  const value = useContext(AuthContext)
  if (!value) throw new Error('useAuth must be used within AuthProvider')
  return value
}
