#!/bin/bash
# Quick Start Script

echo "🚀 Starting Camera Streaming System..."

# Start Docker services
docker compose up -d

echo ""
echo "✅ Services started!"
echo ""
echo "📡 Available endpoints:"
echo "  - MediaMTX Web UI:  http://localhost:8888"
echo "  - Camera API:       http://localhost:5000/api/status"
echo "  - Web Viewer:       Open viewer.html in browser"
echo ""
echo "📹 Add a camera:"
echo '  curl -X POST http://localhost:5000/api/cameras -H "Content-Type: application/json" -d '"'"'{"id":"cam1","name":"My Camera","type":"rtsp","ip":"192.168.0.111","username":"admin","password":"pass","auto_start":true}'"'"''
echo ""
echo "📊 Check status:"
echo "  docker compose ps"
echo "  docker compose logs -f"
echo ""
echo "🎥 View streams:"
echo "  Open viewer.html or go to http://localhost:8888/cam1"
