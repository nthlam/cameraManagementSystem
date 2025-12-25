# Camera Management API Documentation

## 🎯 Tổng quan

API để quản lý cameras và stream qua MediaMTX (RTSP → WebRTC)

**Base URL**: `http://localhost:5000/api`

## 📡 Endpoints

### 1. Lấy danh sách tất cả cameras
```bash
GET /api/cameras
```

**Response:**
```json
{
  "success": true,
  "cameras": {
    "cam1": {
      "name": "Camera Phòng Khách",
      "type": "rtsp",
      "ip": "192.168.0.111",
      "port": 554,
      "active": true,
      "started_at": "2025-12-25T10:30:00"
    }
  },
  "count": 1
}
```

### 2. Thêm camera mới
```bash
POST /api/cameras
Content-Type: application/json

{
  "id": "cam1",
  "name": "Camera Phòng Khách",
  "type": "rtsp",
  "ip": "192.168.0.111",
  "port": 554,
  "username": "admin",
  "password": "password123",
  "stream_path": "stream2",
  "auto_start": true
}
```

**Response:**
```json
{
  "success": true,
  "camera_id": "cam1",
  "message": "Camera added successfully",
  "stream_url": "http://localhost:8888/cam1",
  "rtsp_url": "rtsp://localhost:8554/cam1",
  "webrtc_url": "http://localhost:8889/cam1"
}
```

### 3. Lấy thông tin 1 camera
```bash
GET /api/cameras/{camera_id}
```

### 4. Cập nhật camera
```bash
PUT /api/cameras/{camera_id}
Content-Type: application/json

{
  "name": "Camera Sân Vườn",
  "ip": "192.168.0.112"
}
```

### 5. Xóa camera
```bash
DELETE /api/cameras/{camera_id}
```

### 6. Bật stream
```bash
POST /api/cameras/{camera_id}/start
```

### 7. Tắt stream
```bash
POST /api/cameras/{camera_id}/stop
```

### 8. Status hệ thống
```bash
GET /api/status
```

**Response:**
```json
{
  "success": true,
  "status": "running",
  "total_cameras": 3,
  "active_streams": 2,
  "mediamtx_host": "mediamtx",
  "mediamtx_port": "8889"
}
```

## 🧪 Ví dụ sử dụng

### Thêm camera qua curl
```bash
curl -X POST http://localhost:5000/api/cameras \
  -H "Content-Type: application/json" \
  -d '{
    "id": "cam1",
    "name": "Camera Cửa Chính",
    "type": "rtsp",
    "ip": "192.168.0.111",
    "username": "admin",
    "password": "admin123",
    "stream_path": "stream2",
    "auto_start": true
  }'
```

### Xem stream trên trình duyệt
```javascript
// Mở file HTML với code này
const pc = new RTCPeerConnection({
    iceServers: [{urls: 'stun:stun.l.google.com:19302'}]
});

pc.ontrack = (event) => {
    document.getElementById('video').srcObject = event.streams[0];
};

pc.addTransceiver('video', {direction: 'recvonly'});
pc.addTransceiver('audio', {direction: 'recvonly'});

pc.createOffer().then(d => {
    pc.setLocalDescription(d);
    
    fetch('http://localhost:8889/cam1/whep', {
        method: 'POST',
        headers: {'Content-Type': 'application/sdp'},
        body: d.sdp
    })
    .then(res => res.text())
    .then(sdp => {
        pc.setRemoteDescription({type: 'answer', sdp});
    });
});
```

### Dùng Python requests
```python
import requests

# Thêm camera
response = requests.post('http://localhost:5000/api/cameras', json={
    'id': 'cam2',
    'name': 'Camera Garage',
    'type': 'rtsp',
    'ip': '192.168.0.112',
    'username': 'admin',
    'password': 'pass123',
    'auto_start': True
})

print(response.json())

# Lấy danh sách cameras
cameras = requests.get('http://localhost:5000/api/cameras').json()
print(cameras)

# Bật stream
requests.post('http://localhost:5000/api/cameras/cam2/start')

# Tắt stream
requests.post('http://localhost:5000/api/cameras/cam2/stop')
```

## 🔗 URLs để xem stream

Sau khi thêm camera với ID `cam1`:

- **MediaMTX Web UI**: http://localhost:8888/cam1
- **RTSP**: `rtsp://localhost:8554/cam1`
- **WebRTC (WHEP)**: http://localhost:8889/cam1/whep
- **HLS**: http://localhost:8888/cam1/index.m3u8

## 🎥 Test với VLC Player

```bash
vlc rtsp://localhost:8554/cam1
```

## 📱 Web Client Example

Tạo file `viewer.html`:
```html
<!DOCTYPE html>
<html>
<head>
    <title>Camera Viewer</title>
    <style>
        video { width: 100%; max-width: 800px; }
        .controls { margin: 20px 0; }
        button { padding: 10px 20px; margin: 5px; }
    </style>
</head>
<body>
    <h1>Camera Streams</h1>
    
    <div class="controls">
        <input type="text" id="cameraId" placeholder="Camera ID (cam1)" value="cam1">
        <button onclick="playStream()">Play Stream</button>
        <button onclick="stopStream()">Stop</button>
    </div>
    
    <video id="video" autoplay controls muted></video>
    
    <div id="status"></div>
    
    <script>
        let pc = null;
        
        async function playStream() {
            const cameraId = document.getElementById('cameraId').value;
            
            if (pc) {
                pc.close();
            }
            
            pc = new RTCPeerConnection({
                iceServers: [{urls: 'stun:stun.l.google.com:19302'}]
            });
            
            pc.ontrack = (event) => {
                document.getElementById('video').srcObject = event.streams[0];
                document.getElementById('status').textContent = 'Playing: ' + cameraId;
            };
            
            pc.addTransceiver('video', {direction: 'recvonly'});
            pc.addTransceiver('audio', {direction: 'recvonly'});
            
            const offer = await pc.createOffer();
            await pc.setLocalDescription(offer);
            
            const response = await fetch(`http://localhost:8889/${cameraId}/whep`, {
                method: 'POST',
                headers: {'Content-Type': 'application/sdp'},
                body: offer.sdp
            });
            
            const answer = await response.text();
            await pc.setRemoteDescription({type: 'answer', sdp: answer});
        }
        
        function stopStream() {
            if (pc) {
                pc.close();
                pc = null;
                document.getElementById('video').srcObject = null;
                document.getElementById('status').textContent = 'Stopped';
            }
        }
    </script>
</body>
</html>
```
