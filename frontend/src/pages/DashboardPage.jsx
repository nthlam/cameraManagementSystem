import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api/client.js'
import { useAuth } from '../state/AuthContext.jsx'
import CameraForm from '../components/CameraForm.jsx'

export default function DashboardPage() {
  const { token, user, logout } = useAuth()
  const [cameras, setCameras] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [adding, setAdding] = useState(false)

  async function refresh() {
    setError('')
    setLoading(true)
    try {
      const res = await api.listCameras(token)
      setCameras(res.cameras || [])
    } catch (err) {
      setError(err.message || 'Failed to load cameras')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    refresh()
  }, [])

  return (
    <div className="container">
      <div className="header">
        <div>
          <div className="h1">Dashboard</div>
          <div className="muted" style={{ fontSize: 13 }}>
            Logged in as <b>{user?.username}</b>
          </div>
        </div>
        <div className="row">
          <button className="btn" onClick={refresh} disabled={loading}>
            Refresh
          </button>
          <button className="btn danger" onClick={logout}>
            Logout
          </button>
        </div>
      </div>

      {error ? <div className="error" style={{ marginBottom: 12 }}>{error}</div> : null}

      <div className="grid">
        <div className="card">
          <div className="h1" style={{ marginBottom: 12 }}>Add camera</div>
          <CameraForm
            submitting={adding}
            onSubmit={async (payload) => {
              setAdding(true)
              setError('')
              try {
                await api.addCamera(token, payload)
                await refresh()
              } catch (err) {
                setError(err.message || 'Add camera failed')
              } finally {
                setAdding(false)
              }
            }}
          />
        </div>

        <div className="card">
          <div className="h1" style={{ marginBottom: 12 }}>Your cameras</div>

          {loading ? (
            <div className="muted">Loading...</div>
          ) : cameras.length === 0 ? (
            <div className="muted">No cameras yet.</div>
          ) : (
            <table className="table">
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Location</th>
                  <th>Stream path</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                {cameras.map((c) => (
                  <tr key={c.id}>
                    <td>{c.name}</td>
                    <td className="muted">{c.location || '-'}</td>
                    <td className="muted"><code>{c.stream_path}</code></td>
                    <td style={{ textAlign: 'right' }}>
                      <Link className="btn primary" to={`/camera/${c.id}`}>
                        View
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  )
}
