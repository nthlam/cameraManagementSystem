#!/usr/bin/env python3
"""
Camera Management API Server
Quản lý và stream cameras qua MediaMTX
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os
import subprocess
import signal
import threading
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Configuration
DATA_DIR = "/app/data"
CAMERAS_FILE = os.path.join(DATA_DIR, "cameras.json")
MEDIAMTX_HOST = os.getenv("MEDIAMTX_HOST", "localhost")
MEDIAMTX_PORT = os.getenv("MEDIAMTX_PORT", "8889")

# Active camera processes
active_streams = {}

def load_cameras():
    """Load cameras từ file JSON"""
    if os.path.exists(CAMERAS_FILE):
        with open(CAMERAS_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_cameras(cameras):
    """Save cameras vào file JSON"""
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(CAMERAS_FILE, 'w') as f:
        json.dump(cameras, f, indent=2)

def start_camera_stream(camera_id, camera_config):
    """Start streaming từ camera qua MediaMTX"""
    camera_type = camera_config.get('type', 'rtsp')
    
    if camera_type == 'rtsp':
        # Sử dụng FFmpeg để re-stream RTSP qua MediaMTX
        rtsp_url = f"rtsp://{camera_config['username']}:{camera_config['password']}@{camera_config['ip']}:{camera_config.get('port', 554)}/{camera_config.get('stream_path', 'stream1')}"
        
        cmd = [
            'ffmpeg',
            '-rtsp_transport', 'tcp',
            '-i', rtsp_url,
            '-c:v', 'copy',
            '-c:a', 'aac',
            '-f', 'rtsp',
            f'rtsp://{MEDIAMTX_HOST}:8554/{camera_id}'
        ]
        
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        active_streams[camera_id] = {
            'process': process,
            'started_at': datetime.now().isoformat(),
            'config': camera_config
        }
        
        return True
    
    return False

def stop_camera_stream(camera_id):
    """Stop camera stream"""
    if camera_id in active_streams:
        process = active_streams[camera_id]['process']
        process.send_signal(signal.SIGTERM)
        process.wait(timeout=5)
        del active_streams[camera_id]
        return True
    return False

@app.route('/api/cameras', methods=['GET'])
def get_cameras():
    """Lấy danh sách tất cả cameras"""
    cameras = load_cameras()
    
    # Thêm status cho mỗi camera
    for cam_id, cam_data in cameras.items():
        cam_data['active'] = cam_id in active_streams
        if cam_id in active_streams:
            cam_data['started_at'] = active_streams[cam_id]['started_at']
    
    return jsonify({
        'success': True,
        'cameras': cameras,
        'count': len(cameras)
    })

@app.route('/api/cameras/<camera_id>', methods=['GET'])
def get_camera(camera_id):
    """Lấy thông tin 1 camera"""
    cameras = load_cameras()
    
    if camera_id not in cameras:
        return jsonify({'success': False, 'error': 'Camera not found'}), 404
    
    camera = cameras[camera_id]
    camera['active'] = camera_id in active_streams
    
    return jsonify({
        'success': True,
        'camera': camera
    })

@app.route('/api/cameras', methods=['POST'])
def add_camera():
    """
    Thêm camera mới
    Body: {
        "id": "cam1",
        "name": "Camera Phòng Khách",
        "type": "rtsp",
        "ip": "192.168.0.111",
        "port": 554,
        "username": "admin",
        "password": "password",
        "stream_path": "stream2",
        "auto_start": true
    }
    """
    data = request.json
    
    required_fields = ['id', 'name', 'type', 'ip']
    for field in required_fields:
        if field not in data:
            return jsonify({'success': False, 'error': f'Missing field: {field}'}), 400
    
    cameras = load_cameras()
    camera_id = data['id']
    
    if camera_id in cameras:
        return jsonify({'success': False, 'error': 'Camera ID already exists'}), 409
    
    # Thêm camera vào config
    cameras[camera_id] = {
        'name': data['name'],
        'type': data['type'],
        'ip': data['ip'],
        'port': data.get('port', 554),
        'username': data.get('username', 'admin'),
        'password': data.get('password', ''),
        'stream_path': data.get('stream_path', 'stream1'),
        'created_at': datetime.now().isoformat()
    }
    
    save_cameras(cameras)
    
    # Auto start nếu được yêu cầu
    if data.get('auto_start', False):
        start_camera_stream(camera_id, cameras[camera_id])
    
    return jsonify({
        'success': True,
        'camera_id': camera_id,
        'message': 'Camera added successfully',
        'stream_url': f'http://{MEDIAMTX_HOST}:8888/{camera_id}',
        'rtsp_url': f'rtsp://{MEDIAMTX_HOST}:8554/{camera_id}',
        'webrtc_url': f'http://{MEDIAMTX_HOST}:8889/{camera_id}'
    }), 201

@app.route('/api/cameras/<camera_id>', methods=['PUT'])
def update_camera(camera_id):
    """Cập nhật thông tin camera"""
    cameras = load_cameras()
    
    if camera_id not in cameras:
        return jsonify({'success': False, 'error': 'Camera not found'}), 404
    
    data = request.json
    cameras[camera_id].update(data)
    cameras[camera_id]['updated_at'] = datetime.now().isoformat()
    
    save_cameras(cameras)
    
    # Restart stream nếu đang active
    if camera_id in active_streams:
        stop_camera_stream(camera_id)
        start_camera_stream(camera_id, cameras[camera_id])
    
    return jsonify({
        'success': True,
        'message': 'Camera updated successfully'
    })

@app.route('/api/cameras/<camera_id>', methods=['DELETE'])
def delete_camera(camera_id):
    """Xóa camera"""
    cameras = load_cameras()
    
    if camera_id not in cameras:
        return jsonify({'success': False, 'error': 'Camera not found'}), 404
    
    # Stop stream nếu đang chạy
    if camera_id in active_streams:
        stop_camera_stream(camera_id)
    
    del cameras[camera_id]
    save_cameras(cameras)
    
    return jsonify({
        'success': True,
        'message': 'Camera deleted successfully'
    })

@app.route('/api/cameras/<camera_id>/start', methods=['POST'])
def start_stream(camera_id):
    """Bật stream cho camera"""
    cameras = load_cameras()
    
    if camera_id not in cameras:
        return jsonify({'success': False, 'error': 'Camera not found'}), 404
    
    if camera_id in active_streams:
        return jsonify({'success': False, 'error': 'Stream already active'}), 409
    
    success = start_camera_stream(camera_id, cameras[camera_id])
    
    if success:
        return jsonify({
            'success': True,
            'message': 'Stream started',
            'stream_url': f'http://{MEDIAMTX_HOST}:8888/{camera_id}'
        })
    else:
        return jsonify({'success': False, 'error': 'Failed to start stream'}), 500

@app.route('/api/cameras/<camera_id>/stop', methods=['POST'])
def stop_stream(camera_id):
    """Tắt stream cho camera"""
    if camera_id not in active_streams:
        return jsonify({'success': False, 'error': 'Stream not active'}), 404
    
    success = stop_camera_stream(camera_id)
    
    if success:
        return jsonify({
            'success': True,
            'message': 'Stream stopped'
        })
    else:
        return jsonify({'success': False, 'error': 'Failed to stop stream'}), 500

@app.route('/api/status', methods=['GET'])
def get_status():
    """Lấy status hệ thống"""
    cameras = load_cameras()
    
    return jsonify({
        'success': True,
        'status': 'running',
        'total_cameras': len(cameras),
        'active_streams': len(active_streams),
        'mediamtx_host': MEDIAMTX_HOST,
        'mediamtx_port': MEDIAMTX_PORT
    })

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
