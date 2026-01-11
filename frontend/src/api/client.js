const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000'

async function request(path, { method = 'GET', token, body } = {}) {
  const url = `${API_BASE_URL}${path}`
  const headers = {
    'Content-Type': 'application/json'
  }
  if (token) headers.Authorization = `Bearer ${token}`

  const res = await fetch(url, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined
  })

  const text = await res.text()
  let data
  try {
    data = text ? JSON.parse(text) : null
  } catch {
    data = { raw: text }
  }

  if (!res.ok) {
    const detail = data?.detail || data?.message || text || `HTTP ${res.status}`
    const err = new Error(detail)
    err.status = res.status
    err.data = data
    throw err
  }

  return data
}

export const api = {
  health: () => request('/health'),

  register: (payload) => request('/api/auth/register', { method: 'POST', body: payload }),
  login: (payload) => request('/api/auth/login', { method: 'POST', body: payload }),
  me: (token) => request('/api/auth/me', { token }),

  listCameras: (token) => request('/api/cameras', { token }),
  addCamera: (token, payload) => request('/api/cameras', { method: 'POST', token, body: payload }),
  getCamera: (token, cameraId) => request(`/api/cameras/${cameraId}`, { token }),
  getCameraStreamUrl: (token, cameraId) => request(`/api/cameras/${cameraId}/stream-url`, { token }),
  deleteCamera: (token, cameraId) => request(`/api/cameras/${cameraId}`, { method: 'DELETE', token }),

  startStream: (token, cameraId) => request(`/api/streams/start/${cameraId}`, { method: 'POST', token }),
  stopStream: (token, cameraId) => request(`/api/streams/stop/${cameraId}`, { method: 'POST', token }),
  streamStatus: (token, cameraId) => request(`/api/streams/status/${cameraId}`, { token }),
  activeStreams: (token) => request('/api/streams/active', { token })
}
