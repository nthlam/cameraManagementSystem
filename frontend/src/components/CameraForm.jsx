import React, { useState } from 'react'

export default function CameraForm({ onSubmit, submitting }) {
  const [name, setName] = useState('Test Camera')
  const [rtspUrl, setRtspUrl] = useState('')
  const [description, setDescription] = useState('')
  const [location, setLocation] = useState('')

  return (
    <form
      onSubmit={(e) => {
        e.preventDefault()
        onSubmit({
          name,
          rtsp_url: rtspUrl,
          description,
          location
        })
      }}
      className="grid"
    >
      <div>
        <div className="label">Name</div>
        <input className="input" value={name} onChange={(e) => setName(e.target.value)} />
      </div>
      <div>
        <div className="label">RTSP URL</div>
        <input
          className="input"
          value={rtspUrl}
          onChange={(e) => setRtspUrl(e.target.value)}
          placeholder="rtsp://user:pass@ip:554/stream"
          required
        />
      </div>
      <div>
        <div className="label">Description</div>
        <input className="input" value={description} onChange={(e) => setDescription(e.target.value)} />
      </div>
      <div>
        <div className="label">Location</div>
        <input className="input" value={location} onChange={(e) => setLocation(e.target.value)} />
      </div>

      <div className="row" style={{ gridColumn: '1 / -1', justifyContent: 'flex-end' }}>
        <button className="btn primary" disabled={submitting}>
          {submitting ? 'Adding...' : 'Add camera'}
        </button>
      </div>
    </form>
  )
}
