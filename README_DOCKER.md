
## 📋 Tổng quan
Dự án này bao gồm:
- **MediaMTX**: Media server xử lý WebRTC/RTSP streams
- **WebSocket Server**: Server xử lý control messages
- **Client**: Gửi camera stream (CCTV/PiCamera/Webcam) lên server

## 🚀 Chạy trên Laptop

### 1. Build và chạy containers
```bash
cd "/home/lam/on_class/[PRJ 3]stream_video"
docker-compose up -d
```

### 2. Kiểm tra containers đang chạy
```bash
docker-compose ps
```

### 3. Xem logs
```bash
# Tất cả services
docker-compose logs -f

# Chỉ 1 service cụ thể
docker-compose logs -f mediamtx
docker-compose logs -f websocket_server
```

### 4. Dừng containers
```bash
docker-compose down
```

## 🍓 Triển khai lên Raspberry Pi 5

### Cách 1: Build trên Pi5 (Khuyên dùng)
```bash
# 1. Copy toàn bộ project sang Pi5
scp -r "/home/lam/on_class/[PRJ 3]stream_video" pi@<PI5_IP>:~/

# 2. SSH vào Pi5
ssh pi@<PI5_IP>

# 3. Chạy Docker Compose trên Pi5
cd ~/stream_video
docker-compose up -d
```

### Cách 2: Sử dụng Docker Registry (Nâng cao)
```bash
# Trên Laptop: Build và push images lên Docker Hub
docker login
docker tag stream_video_mediamtx:latest <your-dockerhub>/mediamtx:latest
docker tag stream_video_websocket_server:latest <your-dockerhub>/websocket_server:latest
docker push <your-dockerhub>/mediamtx:latest
docker push <your-dockerhub>/websocket_server:latest

# Trên Pi5: Pull và chạy
docker pull <your-dockerhub>/mediamtx:latest
docker pull <your-dockerhub>/websocket_server:latest
docker-compose up -d
```

### Cách 3: Save/Load Docker Images
```bash
# Trên Laptop: Save images ra file
docker save -o mediamtx.tar stream_video_mediamtx:latest
docker save -o websocket_server.tar stream_video_websocket_server:latest

# Copy sang Pi5
scp mediamtx.tar websocket_server.tar pi@<PI5_IP>:~/

# Trên Pi5: Load images
docker load -i ~/mediamtx.tar
docker load -i ~/websocket_server.tar
cd ~/stream_video
docker-compose up -d
```

## 📷 Chạy Camera Client

### Trên Pi5 (với PiCamera)
```bash
# Edit file send_picamera_stream_to_server.py
# Cập nhật SERVER_IP thành IP của server

# Chạy client (không dùng Docker)
cd python_code/driverless-surveillance-robot/local/
source local_env/bin/activate
python send_picamera_stream_to_server.py
```

Hoặc sử dụng Docker:
```bash
# Tạo Dockerfile.picamera riêng cho Pi5
docker build -f Dockerfile.client -t picamera_client .
docker run --device /dev/video0 -e SERVER_IP=mediamtx picamera_client
```

### Trên Laptop (với CCTV/Webcam)
```bash
# Uncomment phần cctv_client trong docker-compose.yml
# Hoặc chạy trực tiếp:
cd python_code/driverless-surveillance-robot/local/
source local_env/bin/activate
python send_cctv_stream_to_server.py
```

## 🔧 Cấu hình

### Environment Variables
Tạo file `.env`:
```env
CAMERA_IP=192.168.0.111
RTSP_USER=admin
RTSP_PASS=password
SERVER_IP=localhost
SERVER_PORT=8889
MEDIAMTX_ENDPOINT=cam1
```

## 📊 Truy cập Services

- **MediaMTX Web UI**: http://localhost:8888
- **WebSocket Server**: ws://localhost:8080
- **RTSP Stream**: rtsp://localhost:8554/cam1
- **WebRTC Stream**: http://localhost:8889/cam1

## 🐞 Troubleshooting

### Kiểm tra Docker đã cài đặt
```bash
docker --version
docker-compose --version
```

### Cài Docker trên Pi5
```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER
```

### Container không start
```bash
docker-compose logs <service_name>
docker-compose restart <service_name>
```

### Lỗi permission với camera trên Pi5
```bash
# Add user vào video group
sudo usermod -aG video $USER

# Chạy container với privileged mode
docker run --privileged --device /dev/video0 ...
```

## 📝 Lưu ý

- **Trên Pi5**: Cần enable camera interface: `sudo raspi-config`
- **Network**: Đảm bảo Pi5 và Laptop cùng mạng LAN
- **Firewall**: Mở ports 8554, 8889, 8888, 8080
- **Resources**: Pi5 cần ít nhất 2GB RAM để chạy mượt

## ✅ Kết luận

**Đúng rồi!** Khi chuyển code sang Pi5, bạn chỉ cần:
1. Copy project folder sang Pi5
2. Chạy `docker-compose up -d`
3. Docker sẽ tự build và chạy môi trường

Không cần cài đặt Python packages thủ công! Docker đã đóng gói hết.
