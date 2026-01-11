import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../state/AuthContext.jsx'

export default function LoginPage() {
  const { login } = useAuth()
  const nav = useNavigate()

  const [username, setUsername] = useState('test_user')
  const [password, setPassword] = useState('test_password')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  return (
    <div className="container" style={{ maxWidth: 520 }}>
      <div className="header">
        <div className="h1">Login</div>
      </div>

      <div className="card">
        {error ? <div className="error" style={{ marginBottom: 12 }}>{error}</div> : null}

        <form
          onSubmit={async (e) => {
            e.preventDefault()
            setError('')
            setLoading(true)
            try {
              await login(username, password)
              nav('/', { replace: true })
            } catch (err) {
              setError(err.message || 'Login failed')
            } finally {
              setLoading(false)
            }
          }}
        >
          <div style={{ marginBottom: 12 }}>
            <div className="label">Username</div>
            <input className="input" value={username} onChange={(e) => setUsername(e.target.value)} />
          </div>
          <div style={{ marginBottom: 12 }}>
            <div className="label">Password</div>
            <input
              className="input"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </div>
          <button className="btn primary" disabled={loading} style={{ width: '100%' }}>
            {loading ? 'Logging in...' : 'Login'}
          </button>

          <div className="muted" style={{ marginTop: 12, fontSize: 12 }}>
            Backend base URL is controlled by <code>VITE_API_BASE_URL</code>.
          </div>
        </form>
      </div>
    </div>
  )
}
