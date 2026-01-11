#!/bin/bash
# Setup script for Camera Streaming Backend

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$SCRIPT_DIR"
BACKEND_DIR="$PROJECT_DIR/backend"

echo "======================================"
echo "Camera Streaming Backend - Setup"
echo "======================================"
echo ""

# Check if running on Raspberry Pi 5
if [ -f /proc/device-tree/model ]; then
    MODEL=$(cat /proc/device-tree/model)
    echo "Detected device: $MODEL"
else
    echo "Running on: Linux $(uname -m)"
fi
echo ""

# Update system packages
echo "[1/6] Updating system packages..."
sudo apt update

# Install system dependencies
echo ""
echo "[2/6] Installing system dependencies..."
sudo apt install -y \
    python3 \
    python3-pip \
    python3-venv \
    ffmpeg \
    wget \
    tar

# Download MediaMTX
echo ""
echo "[3/6] Downloading MediaMTX v1.15.5..."
MEDIAMTX_VERSION="v1.15.5"
MEDIAMTX_ARCH="arm64v8"  # For Pi5, use amd64 for x86_64

# Detect architecture
ARCH=$(uname -m)
if [ "$ARCH" = "x86_64" ]; then
    MEDIAMTX_ARCH="amd64"
elif [ "$ARCH" = "aarch64" ] || [ "$ARCH" = "arm64" ]; then
    MEDIAMTX_ARCH="arm64v8"
else
    echo "Unsupported architecture: $ARCH"
    exit 1
fi

MEDIAMTX_URL="https://github.com/bluenviron/mediamtx/releases/download/${MEDIAMTX_VERSION}/mediamtx_${MEDIAMTX_VERSION}_linux_${MEDIAMTX_ARCH}.tar.gz"

cd "$PROJECT_DIR"

if [ ! -f mediamtx ]; then
    wget -q $MEDIAMTX_URL -O mediamtx.tar.gz
    tar -xzf mediamtx.tar.gz
    rm mediamtx.tar.gz
    chmod +x mediamtx
    echo "✓ MediaMTX installed"
else
    echo "✓ MediaMTX already installed"
fi

# Create Python virtual environment
echo ""
echo "[4/6] Creating Python virtual environment..."
cd "$BACKEND_DIR"

if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Install Python dependencies
echo ""
echo "[5/6] Installing Python dependencies..."
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
echo "✓ Python packages installed"

# Create .env file if not exists
echo ""
echo "[6/6] Checking .env configuration..."
if [ ! -f .env ]; then
    if [ -f .env.example ]; then
        echo "Creating .env from .env.example..."
        cp .env.example .env
    else
        cat > .env <<'EOF'
MONGODB_URI=
MONGODB_DB_NAME=surveillance_system

JWT_SECRET_KEY=
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=1440

PUBLIC_IP=
BE_HOST=0.0.0.0
BE_PORT=5000
BE_DEBUG=False

CORS_ORIGINS=*

MEDIAMTX_RTSP_PORT=8554
MEDIAMTX_WEBRTC_PORT=8889
MEDIAMTX_HLS_PORT=8888
EOF
    fi
    echo ""
    echo "⚠️  IMPORTANT: Edit backend/.env file with your settings:"
    echo "   - MONGODB_URI: Your MongoDB Atlas connection string"
    echo "   - JWT_SECRET_KEY: Generate a random secret key"
    echo "   - PUBLIC_IP: Your server's public IP address"
    echo ""
else
    echo "✓ .env file already exists"
fi

echo ""
echo "======================================"
echo "Setup Complete!"
echo "======================================"
echo ""
echo "Next steps:"
echo "1. Edit backend/.env file with your credentials"
echo "2. Run: ./start_new.sh"
echo ""
