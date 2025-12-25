# 📹 MediaMTX Camera Streaming System

## 🎯 Tổng quan

Hệ thống stream camera đơn giản với:
- ✅ **MediaMTX**: Convert RTSP → WebRTC/HLS
- ✅ **Camera API**: REST API để quản lý cameras
- ✅ **Web Viewer**: Xem stream trên trình duyệt

**Đã XÓA**: WebSocket server cho điều khiển xe (không cần thiết)

## 🚀 Khởi chạy nhanh

```bash
# 1. Start Docker services
cd "/home/lam/on_class/[PRJ 3]stream_video"
docker compose up -d

# 2. Kiểm tra services đang chạy
docker compose ps

# 3. Xem logs
docker compose logs -f
```

## 📡 Services đang chạy

| Service | Port | Mô tả |
|---------|------|-------|
| **MediaMTX** | 8888 | Web UI xem streams |
| **MediaMTX RTSP** | 8554 | RTSP input/output |
| **MediaMTX WebRTC** | 8889 | WebRTC WHIP/WHEP |
| **Camera API** | 5000 | REST API quản lý cameras |

## 🎥 Thêm camera qua API

### Cách 1: Dùng curl
```bash
curl -X POST http://localhost:5000/api/cameras \
  -H "Content-Type: application/json" \
  -d '{
    "id": "cam1",
    "name": "Camera Phòng Khách",
    "type": "rtsp",
    "ip": "192.168.0.111",
    "port": 554,
    "username": "admin",
    "password": "password123",
    "stream_path": "stream2",
    "auto_start": true
  }'
```

### Cách 2: Dùng Python
```python
import requests

response = requests.post('http://localhost:5000/api/cameras', json={
    'id': 'cam2',
    'name': 'Camera Cửa Chính',
    'type': 'rtsp',
    'ip': '192.168.0.112',
    'username': 'admin',
    'password': 'admin123',
    'stream_path': 'stream1',
    'auto_start': True
})

print(response.json())
```

### Cách 3: Dùng Postman
```
POST http://localhost:5000/api/cameras
Content-Type: application/json

{
  "id": "cam3",
  "name": "Camera Garage",
  "type": "rtsp",
  "ip": "192.168.0.113",
  "username": "admin",
  "password": "pass123",
  "auto_start": true
}
```

## 🌐 Xem stream

### Option 1: Web Viewer (Khuyên dùng)
```bash
# Mở file viewer.html trong trình duyệt
firefox viewer.html
# Hoặc
google-chrome viewer.html
```

### Option 2: MediaMTX Web UI
```
http://localhost:8888/cam1
```

### Option 3: VLC Player
```bash
vlc rtsp://localhost:8554/cam1
```

### Option 4: FFplay
```bash
ffplay http://localhost:8888/cam1/index.m3u8
```

## 📚 API Endpoints

Xem chi tiết tại [API_DOCS.md](API_DOCS.md)

**Tóm tắt:**
```bash
# Danh sách cameras
GET http://localhost:5000/api/cameras

# Thêm camera
POST http://localhost:5000/api/cameras

# Xóa camera
DELETE http://localhost:5000/api/cameras/{camera_id}

# Bật stream
POST http://localhost:5000/api/cameras/{camera_id}/start

# Tắt stream
POST http://localhost:5000/api/cameras/{camera_id}/stop

# Status hệ thống
GET http://localhost:5000/api/status
```

## 🍓 Triển khai lên Raspberry Pi 5

```bash
# 1. Copy toàn bộ project sang Pi5
scp -r "/home/lam/on_class/[PRJ 3]stream_video" pi@<PI5_IP>:~/

# 2. SSH vào Pi5
ssh pi@<PI5_IP>

# 3. Chạy Docker
cd ~/stream_video
docker compose up -d

# 4. Kiểm tra
docker compose ps
docker compose logs -f
```

## 🔧 Quản lý Docker

```bash
# Xem logs
docker compose logs -f mediamtx
docker compose logs -f camera_api

# Restart service
docker compose restart mediamtx
docker compose restart camera_api

# Dừng tất cả
docker compose stop

# Dừng và xóa
docker compose down

# Rebuild sau khi sửa code
docker compose up -d --build

# Xóa container cũ (orphan)
docker compose down --remove-orphans
```

## 📂 Cấu trúc thư mục

```
/home/lam/on_class/[PRJ 3]stream_video/
├── api_server/                  # Camera Management API
│   ├── camera_api.py           # REST API server
│   └── requirements.txt        # Python dependencies
├── camera_data/                # Lưu config cameras (tự động tạo)
│   └── cameras.json           # Database cameras
├── streams/                    # Stream data (tự động tạo)
├── docker-compose.yml          # Docker orchestration
├── Dockerfile.mediamtx         # MediaMTX container
├── Dockerfile.camera_api       # API container
├── mediamtx.yml               # MediaMTX config
├── viewer.html                # Web viewer
├── API_DOCS.md               # API documentation
└── README.md                 # File này
```

## 🧪 Test hệ thống

### 1. Kiểm tra API đang chạy
```bash
curl http://localhost:5000/api/status
```

### 2. Kiểm tra MediaMTX
```bash
curl http://localhost:8888
```

### 3. Thêm camera test
```bash
curl -X POST http://localhost:5000/api/cameras \
  -H "Content-Type: application/json" \
  -d '{
    "id": "test",
    "name": "Test Camera",
    "type": "rtsp",
    "ip": "192.168.0.100",
    "username": "admin",
    "password": "admin",
    "auto_start": false
  }'
```

### 4. Xem danh sách cameras
```bash
curl http://localhost:5000/api/cameras | jq
```

## 🎯 Workflow hoàn chỉnh

```
1. RTSP Camera (192.168.0.111)
         ↓
2. Camera API (thêm camera qua POST /api/cameras)
         ↓
3. FFmpeg (re-stream RTSP)
         ↓
4. MediaMTX (convert sang WebRTC/HLS)
         ↓
5. Browser/VLC (xem stream)
```

## ❓ FAQ

**Q: Làm thế nào để xem stream từ Pi Camera?**
A: Trên Pi5, chạy script Python trực tiếp:
```bash
cd python_code/driverless-surveillance-robot/local/
source local_env/bin/activate
# Sửa SERVER_IP trong file thành IP của server
python send_picamera_stream_to_server.py
```

**Q: Camera không kết nối được?**
A: Kiểm tra:
- Camera có ping được không: `ping 192.168.0.111`
- RTSP credentials đúng chưa
- Port 554 có mở không
- Xem logs: `docker compose logs -f camera_api`

**Q: Làm sao xóa hết cameras?**
A: Xóa file config:
```bash
rm camera_data/cameras.json
docker compose restart camera_api
```

**Q: Muốn thay đổi port API?**
A: Sửa trong `docker-compose.yml`:
```yaml
camera_api:
  ports:
    - "3000:5000"  # Host:Container
```

**Q: Làm sao xem nhiều cameras cùng lúc?**
A: Mở nhiều tab browser với viewer.html, mỗi tab chọn camera khác nhau.

## 📝 Lưu ý

- ✅ Không cần cài Python packages thủ công
- ✅ Docker tự động quản lý môi trường
- ✅ Config cameras lưu tại `camera_data/cameras.json`
- ✅ Mỗi camera cần ID unique (cam1, cam2, ...)
- ⚠️ Đảm bảo network giữa cameras và server thông suốt
- ⚠️ MediaMTX cần ports 8554, 8888, 8889 mở

## 🔗 Links hữu ích

- **MediaMTX Docs**: https://github.com/bluenviron/mediamtx
- **WebRTC**: https://webrtc.org/
- **WHIP/WHEP**: https://www.ietf.org/archive/id/draft-ietf-wish-whip-01.html

---

**Tạo bởi**: Camera Streaming System v2.0  
**Ngày**: December 25, 2025
