import React, { useEffect, useMemo, useRef, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import Hls from 'hls.js'
import { api } from '../api/client.js'
import { useAuth } from '../state/AuthContext.jsx'

function toHlsManifestUrl(hlsBaseUrl) {
  if (!hlsBaseUrl) return ''
  // MediaMTX HLS is typically served as: /<path>/index.m3u8
  if (hlsBaseUrl.endsWith('.m3u8')) return hlsBaseUrl
  const trimmed = hlsBaseUrl.endsWith('/') ? hlsBaseUrl.slice(0, -1) : hlsBaseUrl
  return `${trimmed}/index.m3u8`
}

export default function CameraPage() {
  const { cameraId } = useParams()
  const { token } = useAuth()

  const videoRef = useRef(null)

  const [camera, setCamera] = useState(null)
  const [streamUrls, setStreamUrls] = useState(null)
  const [status, setStatus] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const hlsManifest = useMemo(() => toHlsManifestUrl(streamUrls?.stream_urls?.hls), [streamUrls])

  async function refresh() {
    setError('')
    try {
      const [cam, urls, st] = await Promise.all([
        api.getCamera(token, cameraId),
        api.getCameraStreamUrl(token, cameraId),
        api.streamStatus(token, cameraId).catch(() => null)
      ])
      setCamera(cam.camera)
      setStreamUrls(urls)
      setStatus(st)
    } catch (err) {
      setError(err.message || 'Failed to load camera')
    }
  }

  useEffect(() => {
    refresh()
  }, [cameraId])

  useEffect(() => {
    const video = videoRef.current
    if (!video) return

    // cleanup old hls instance
    let hls

    if (hlsManifest) {
      if (video.canPlayType('application/vnd.apple.mpegurl')) {
        video.src = hlsManifest
      } else if (Hls.isSupported()) {
        hls = new Hls({ lowLatencyMode: true })
        hls.loadSource(hlsManifest)
        hls.attachMedia(video)
      } else {
        setError('HLS is not supported by this browser.')
      }
    }

    return () => {
      if (hls) hls.destroy()
    }
  }, [hlsManifest])

  return (
    <div className="container">
      <div className="header">
        <div>
          <div className="h1">Camera</div>
          <div className="muted" style={{ fontSize: 13 }}>
            <code>{cameraId}</code>
          </div>
        </div>
        <div className="row">
          <button className="btn" onClick={refresh}>Refresh</button>
          <Link className="btn" to="/">Back</Link>
        </div>
      </div>

      {error ? <div className="error" style={{ marginBottom: 12 }}>{error}</div> : null}

      <div className="grid">
        <div className="card">
          <div className="h1" style={{ marginBottom: 12 }}>Live view (HLS)</div>
          <div className="video">
            <video ref={videoRef} controls autoPlay muted playsInline style={{ width: '100%' }} />
          </div>
          <div className="muted" style={{ marginTop: 8, fontSize: 12 }}>
            If video is black, you likely need to click <b>Start stream</b> (FFmpeg re-stream to MediaMTX).
          </div>

          <div className="row" style={{ marginTop: 12, justifyContent: 'flex-end' }}>
            <button
              className="btn primary"
              disabled={busy}
              onClick={async () => {
                setBusy(true)
                setError('')
                try {
                  await api.startStream(token, cameraId)
                  await refresh()
                } catch (err) {
                  setError(err.message || 'Start stream failed')
                } finally {
                  setBusy(false)
                }
              }}
            >
              Start stream
            </button>
            <button
              className="btn"
              disabled={busy}
              onClick={async () => {
                setBusy(true)
                setError('')
                try {
                  await api.stopStream(token, cameraId)
                  await refresh()
                } catch (err) {
                  setError(err.message || 'Stop stream failed')
                } finally {
                  setBusy(false)
                }
              }}
            >
              Stop stream
            </button>
          </div>
        </div>

        <div className="card">
          <div className="h1" style={{ marginBottom: 12 }}>Details</div>
          <div className="muted" style={{ fontSize: 13, marginBottom: 8 }}>
            Name: <b>{camera?.name || '-'}</b>
          </div>
          <div className="muted" style={{ fontSize: 13, marginBottom: 8 }}>
            Stream path: <code>{camera?.stream_path || '-'}</code>
          </div>
          <div className="muted" style={{ fontSize: 13, marginBottom: 8 }}>
            is_streaming: <b>{String(status?.is_streaming ?? camera?.is_streaming ?? false)}</b>
          </div>

          <div className="h1" style={{ margin: '16px 0 8px' }}>URLs</div>
          <div className="code">
            {JSON.stringify(streamUrls?.stream_urls || {}, null, 2)}
          </div>

          <div className="muted" style={{ marginTop: 8, fontSize: 12 }}>
            HLS manifest used by the player:
            <div><code>{hlsManifest || '(none)'}</code></div>
          </div>
        </div>
      </div>
    </div>
  )
}
