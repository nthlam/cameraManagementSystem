#!/usr/bin/env python3
"""
Camera Streaming Backend API
Main FastAPI Application
"""

import os
import sys
import time
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from starlette.requests import Request
from starlette.responses import Response

# Load environment variables
load_dotenv()

# Import utilities
from utils.db import test_connection, get_db

# Import routes
from routes.auth import router as auth_router
from routes.cameras import router as cameras_router
from routes.streams import router as streams_router, cleanup_all_streams

# Create FastAPI app
app = FastAPI(
    title="Camera Streaming API",
    description="Backend API for camera streaming with MediaMTX",
    version="1.0.0"
)

# Configure CORS
origins = os.getenv('CORS_ORIGINS', '*')
if origins == '*':
    origins = ["*"]
else:
    origins = origins.split(',')

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

@app.middleware("http")
async def log_http_requests(request: Request, call_next):
    start = time.time()
    req_body = await request.body()

    print("\n--- Incoming Request ---")
    print(f"{request.method} {request.url.path}")
    if request.url.query:
        print(f"Query: {request.url.query}")
    print(f"Headers: {dict(request.headers)}")
    if req_body:
        try:
            print(f"Body: {req_body.decode('utf-8', errors='replace')}")
        except Exception:
            print(f"Body (bytes): {req_body}")

    response = await call_next(request)

    resp_body = b""
    async for chunk in response.body_iterator:
        resp_body += chunk

    duration_ms = int((time.time() - start) * 1000)
    print("--- Outgoing Response ---")
    print(f"Status: {response.status_code} ({duration_ms}ms)")
    print(f"Headers: {dict(response.headers)}")
    if resp_body:
        try:
            print(f"Body: {resp_body.decode('utf-8', errors='replace')}")
        except Exception:
            print(f"Body (bytes): {resp_body}")

    return Response(
        content=resp_body,
        status_code=response.status_code,
        headers=dict(response.headers),
        media_type=response.media_type,
    )

# Startup event
@app.on_event("startup")
async def startup_event():
    """Test MongoDB connection on startup"""
    print("Testing MongoDB connection...")
    if not test_connection():
        print("ERROR: Failed to connect to MongoDB!")
        print("Please check your MONGODB_URI in .env file")
        sys.exit(1)
    print("✓ MongoDB connected successfully")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    cleanup_all_streams()

# Include routers
app.include_router(auth_router, prefix="/api/auth", tags=["Authentication"])
app.include_router(cameras_router, prefix="/api/cameras", tags=["Cameras"])
app.include_router(streams_router, prefix="/api/streams", tags=["Streams"])

# Root endpoint
@app.get("/")
async def root():
    """API root endpoint"""
    return {
        'success': True,
        'message': 'Camera Streaming API',
        'version': '1.0.0',
        'docs': '/docs',
        'endpoints': {
            'auth': '/api/auth/*',
            'cameras': '/api/cameras/*',
            'streams': '/api/streams/*'
        }
    }

# Health check endpoint
@app.get("/health")
async def health():
    """Health check endpoint"""
    try:
        # Test database connection
        db = get_db()
        db.command('ping')
        db_status = 'connected'
    except Exception as e:
        db_status = f'error: {str(e)}'
    
    return {
        'success': True,
        'status': 'healthy',
        'database': db_status
    }

# Cleanup on shutdown
import atexit
atexit.register(cleanup_all_streams)

if __name__ == '__main__':
    # Get configuration from environment
    host = os.getenv('BE_HOST', '0.0.0.0')
    port = int(os.getenv('BE_PORT', 5000))
    debug = os.getenv('BE_DEBUG', 'False').lower() == 'true'
    
    print(f"\nStarting Camera Streaming API on {host}:{port}")
    print(f"Debug mode: {debug}")
    print("-" * 50)
if __name__ == '__main__':
    import uvicorn
    
    # Get configuration from environment
    host = os.getenv('BE_HOST', '0.0.0.0')
    port = int(os.getenv('BE_PORT', 5000))
    reload = os.getenv('BE_DEBUG', 'False').lower() == 'true'
    
    print(f"\nStarting Camera Streaming API on {host}:{port}")
    print(f"Reload mode: {reload}")
    print(f"Docs: http://{host}:{port}/docs")
    print("-" * 50)
    
    uvicorn.run("app:app", host=host, port=port, reload=reload)