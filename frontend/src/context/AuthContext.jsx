import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { authService } from '../services'
import { TOKEN_KEY } from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(!!localStorage.getItem(TOKEN_KEY))

  const logout = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY)
    setUser(null)
  }, [])

  useEffect(() => {
    if (!localStorage.getItem(TOKEN_KEY)) return
    authService
      .me()
      .then(setUser)
      .catch(logout)
      .finally(() => setLoading(false))
  }, [logout])

  useEffect(() => {
    window.addEventListener('careerpilot:logout', logout)
    return () => window.removeEventListener('careerpilot:logout', logout)
  }, [logout])

  const saveSession = (data) => {
    localStorage.setItem(TOKEN_KEY, data.access_token)
    setUser(data.user)
  }

  const login = async (creds) => saveSession(await authService.login(creds))
  const register = async (data) => saveSession(await authService.register(data))

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout }}>{children}</AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
