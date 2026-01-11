# Camera Streaming Backend - Non-Docker Deployment

Backend API cho hệ thống streaming camera sử dụng BE + MongoDB Atlas + JWT authentication.

## Architecture

```
┌─────────────┐      RTSP       ┌──────────┐     WebRTC/HLS    ┌─────────┐
│   Camera    │ ───────────────> │ MediaMTX │ ───────────────> │ Browser │
│ (Pi5/Cloud) │                  │  Server  │                   │         │
└─────────────┘                  └──────────┘                   └─────────┘
                                      ▲
                                      │ API Control
                                      │
                                ┌─────┴──────┐
                                │ BE API  │
                                │  + MongoDB │
                                │  + JWT     │
                                └────────────┘
```

## Requirements

- **OS**: Ubuntu 22.04+ / Raspberry Pi OS (64-bit)
- **Python**: 3.11+
- **FFmpeg**: 6.0+
- **MongoDB Atlas**: Free tier account
- **Network**: Public IP hoặc NAT forwarding

## Quick Start

### 1. Setup

```bash
# Clone project
cd "/home/lam/on_class/[PRJ 3]stream_video"

# Run setup script
chmod +x setup.sh
./setup.sh
```

Setup script sẽ:
- Cài đặt system dependencies (python3, ffmpeg, etc.)
- Tải MediaMTX binary
- Tạo Python virtual environment
- Cài đặt Python packages
- Tạo file `.env` từ template

### 2. Configuration

Edit file `backend/.env`:

```bash
# MongoDB Atlas
MONGODB_URI=mongodb+srv://<user>:<password>@cluster0.0lnby1f.mongodb.net/camera_streaming?retryWrites=true&w=majority

# JWT Authentication
JWT_SECRET_KEY=your-very-secure-random-secret-key-change-this
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=1440

# Server Configuration
PUBLIC_IP=your.server.ip.address
BE_HOST=0.0.0.0
BE_PORT=5000
BE_DEBUG=False

# CORS (comma-separated origins)
CORS_ORIGINS=http://localhost:3000,https://yourfrontend.com

# MediaMTX Ports
MEDIAMTX_RTSP_PORT=8554
MEDIAMTX_WEBRTC_PORT=8889
MEDIAMTX_HLS_PORT=8888
```

**Generate JWT Secret:**
```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

### 3. Start Services

```bash
./start_new.sh
```

Services sẽ chạy:
- MediaMTX: ports 8554 (RTSP), 8889 (WebRTC), 8888 (HLS)
- BE API: port 5000

### 4. Stop Services

```bash
./stop_new.sh
```

## API Endpoints

### Authentication

#### Register User
```bash
POST /api/auth/register
Content-Type: application/json

{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "securepass123"
}

# Response:
{
  "success": true,
  "message": "User registered successfully",
  "user": {
    "id": "67abc123...",
    "username": "john_doe",
    "email": "john@example.com"
  },
  "token": "eyJhbGciOiJIUzI1NiIs..."
}
```

#### Login
```bash
POST /api/auth/login
Content-Type: application/json

{
  "username": "john_doe",
  "password": "securepass123"
}

# Response:
{
  "success": true,
  "message": "Login successful",
  "user": { ... },
  "token": "eyJhbGciOiJIUzI1NiIs..."
}
```

#### Get Current User
```bash
GET /api/auth/me
Authorization: Bearer <token>

# Response:
{
  "success": true,
  "user": {
    "id": "67abc123...",
    "username": "john_doe",
    "email": "john@example.com",
    "created_at": "2025-01-15T10:30:00Z"
  }
}
```

### Camera Management

#### List Cameras
```bash
GET /api/cameras
Authorization: Bearer <token>

# Response:
{
  "success": true,
  "cameras": [
    {
      "id": "67def456...",
      "name": "Entrance Camera",
      "rtsp_url": "rtsp://192.168.1.100:554/stream1",
      "stream_path": "cam_67def456",
      "description": "Main entrance",
      "location": "Front door",
      "is_streaming": false,
      "created_at": "2025-01-15T11:00:00Z"
    }
  ]
}
```

#### Add Camera
```bash
POST /api/cameras
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Entrance Camera",
  "rtsp_url": "rtsp://192.168.1.100:554/stream1",
  "description": "Main entrance surveillance",
  "location": "Front door"
}

# Response:
{
  "success": true,
  "message": "Camera added successfully",
  "camera": { ... }
}
```

#### Update Camera
```bash
PUT /api/cameras/<camera_id>
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Updated Name",
  "description": "Updated description"
}
```

#### Delete Camera
```bash
DELETE /api/cameras/<camera_id>
Authorization: Bearer <token>
```

#### Get Stream URLs
```bash
GET /api/cameras/<camera_id>/stream-url
Authorization: Bearer <token>

# Response:
{
  "success": true,
  "stream_urls": {
    "rtsp": "rtsp://<PUBLIC_IP>:8554/cam_67def456",
    "webrtc": "http://<PUBLIC_IP>:8889/cam_67def456",
    "hls": "http://<PUBLIC_IP>:8888/cam_67def456"
  }
}
```

### Stream Control

#### Start Stream
```bash
POST /api/streams/start/<camera_id>
Authorization: Bearer <token>

# Response:
{
  "success": true,
  "message": "Stream started successfully",
  "stream_urls": { ... },
  "process_id": 12345
}
```

#### Stop Stream
```bash
POST /api/streams/stop/<camera_id>
Authorization: Bearer <token>
```

#### Check Stream Status
```bash
GET /api/streams/status/<camera_id>
Authorization: Bearer <token>

# Response:
{
  "success": true,
  "camera_id": "67def456...",
  "is_streaming": true,
  "process_id": 12345,
  "stream_urls": { ... }
}
```

#### List Active Streams
```bash
GET /api/streams/active
Authorization: Bearer <token>

# Response:
{
  "success": true,
  "active_streams": [
    {
      "camera_id": "67def456...",
      "camera_name": "Entrance Camera",
      "process_id": 12345,
      "stream_urls": { ... }
    }
  ],
  "count": 1
}
```

## Database Schema

### Users Collection
```javascript
{
  _id: ObjectId("67abc123..."),
  username: "john_doe",
  email: "john@example.com",
  password_hash: "$2b$12$...",  // bcrypt hashed
  is_active: true,
  created_at: ISODate("2025-01-15T10:30:00Z"),
  updated_at: ISODate("2025-01-15T10:30:00Z")
}
```

### Cameras Collection
```javascript
{
  _id: ObjectId("67def456..."),
  user_id: ObjectId("67abc123..."),
  name: "Entrance Camera",
  rtsp_url: "rtsp://192.168.1.100:554/stream1",
  stream_path: "cam_67def456",  // Generated from _id
  description: "Main entrance surveillance",
  location: "Front door",
  is_streaming: false,
  stream_process_id: null,
  created_at: ISODate("2025-01-15T11:00:00Z"),
  updated_at: ISODate("2025-01-15T11:00:00Z")
}
```

## Deployment

### Raspberry Pi 5

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Run setup
./setup.sh

# Edit .env with MongoDB Atlas URI
nano backend/.env

# Start services
./start_new.sh

# Check status
curl http://localhost:5000/health
```

### Cloud Server (AWS/GCP/Azure)

Same steps as Pi5. Ensure ports are open:
- 5000: BE API
- 8554: RTSP
- 8889: WebRTC
- 8888: HLS

### systemd Services (Production)

Create `/etc/systemd/system/mediamtx.service`:
```ini
[Unit]
Description=MediaMTX Streaming Server
After=network.target

[Service]
Type=simple
User=lam
WorkingDirectory=/home/lam/on_class/[PRJ 3]stream_video
ExecStart=/home/lam/on_class/[PRJ 3]stream_video/mediamtx
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Create `/etc/systemd/system/camera-api.service`:
```ini
[Unit]
Description=Camera Streaming API
After=network.target mediamtx.service

[Service]
Type=simple
User=lam
WorkingDirectory=/home/lam/on_class/[PRJ 3]stream_video/backend
Environment="PATH=/home/lam/on_class/[PRJ 3]stream_video/backend/venv/bin"
ExecStart=/home/lam/on_class/[PRJ 3]stream_video/backend/venv/bin/gunicorn -w 4 -b 0.0.0.0:5000 app:app
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable mediamtx camera-api
sudo systemctl start mediamtx camera-api
```

## Troubleshooting

### Check logs
```bash
# MediaMTX
tail -f logs/mediamtx.log

# BE API
tail -f logs/BE.log
```

### Check processes
```bash
# MediaMTX
pgrep -a mediamtx

# BE
lsof -i:5000
```

### MongoDB connection issues
```bash
# Test connection from Python
python3 -c "
from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv('backend/.env')
uri = os.getenv('MONGODB_URI')
client = MongoClient(uri)
print(client.admin.command('ping'))
"
```

### FFmpeg not found
```bash
# Install FFmpeg
sudo apt install ffmpeg

# Verify
ffmpeg -version
```

## License

MIT License
