import React, { createContext, useContext, useEffect, useMemo, useState } from 'react'
import { api } from '../api/client.js'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem('token') || '')
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let cancelled = false

    async function load() {
      try {
        if (!token) {
          if (!cancelled) setUser(null)
          return
        }
        const res = await api.me(token)
        if (!cancelled) setUser(res.user)
      } catch {
        if (!cancelled) {
          setUser(null)
          setToken('')
          localStorage.removeItem('token')
        }
      } finally {
        if (!cancelled) setLoading(false)
      }
    }

    setLoading(true)
    load()

    return () => {
      cancelled = true
    }
  }, [token])

  const value = useMemo(
    () => ({
      token,
      user,
      loading,
      async login(username, password) {
        const res = await api.login({ username, password })
        setToken(res.token)
        localStorage.setItem('token', res.token)
        setUser(res.user)
      },
      logout() {
        setToken('')
        setUser(null)
        localStorage.removeItem('token')
      }
    }),
    [token, user, loading]
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within AuthProvider')
  return ctx
}
