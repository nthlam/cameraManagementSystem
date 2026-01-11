#!/usr/bin/env python3
"""
Stream Control Routes for FastAPI
Endpoints: /api/streams/*
"""

from fastapi import APIRouter, HTTPException, status, Depends
from bson import ObjectId
from utils.db import get_cameras_collection
from models.camera import Camera
from middleware.auth import get_current_user
from utils.mediamtx_client import MediaMTXClient, MediaMTXError

router = APIRouter()

_mediamtx = MediaMTXClient()

@router.post('/start/{camera_id}')
async def start_stream(camera_id: str, current_user: dict = Depends(get_current_user)):
    """
    Start streaming from camera to MediaMTX
    
    POST /api/streams/start/<camera_id>
    Headers: Authorization: Bearer <token>
    """
    try:
        cameras_collection = get_cameras_collection()
        user_id = current_user['user_id']
        
        # Check camera exists and belongs to user
        camera = cameras_collection.find_one({
            '_id': ObjectId(camera_id),
            'user_id': ObjectId(user_id)
        })
        
        if not camera:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Camera not found'
            )
        
        stream_path = camera.get('stream_path')
        rtsp_input = camera.get('rtsp_url')
        if not stream_path:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='Camera stream_path is missing'
            )
        if not rtsp_input:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='Camera rtsp_url is missing'
            )

        try:
            _mediamtx.add_path(stream_path, rtsp_input, source_on_demand=True)
        except MediaMTXError as e:
            raise HTTPException(status_code=e.status_code, detail=e.detail)

        cameras_collection.update_one(
            {'_id': ObjectId(camera_id)},
            {
                '$set': {
                    'is_streaming': True
                }
            }
        )

        camera['is_streaming'] = True

        return {
            'success': True,
            'message': 'Stream started successfully',
            'stream_urls': Camera.get_stream_urls(camera)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post('/stop/{camera_id}')
async def stop_stream(camera_id: str, current_user: dict = Depends(get_current_user)):
    """
    Stop streaming from camera
    
    POST /api/streams/stop/<camera_id>
    Headers: Authorization: Bearer <token>
    """
    try:
        cameras_collection = get_cameras_collection()
        user_id = current_user['user_id']
        
        # Check camera exists and belongs to user
        camera = cameras_collection.find_one({
            '_id': ObjectId(camera_id),
            'user_id': ObjectId(user_id)
        })
        
        if not camera:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Camera not found'
            )
        
        stream_path = camera.get('stream_path')
        if not stream_path:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='Camera stream_path is missing'
            )

        try:
            _mediamtx.delete_path(stream_path)
        except MediaMTXError as e:
            # If the path doesn't exist, treat as already stopped
            if e.status_code != status.HTTP_404_NOT_FOUND:
                raise HTTPException(status_code=e.status_code, detail=e.detail)
        
        # Update camera status in database
        cameras_collection.update_one(
            {'_id': ObjectId(camera_id)},
            {
                '$set': {
                    'is_streaming': False
                }
            }
        )

        return {
            'success': True,
            'message': 'Stream stopped successfully'
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get('/status/{camera_id}')
async def stream_status(camera_id: str, current_user: dict = Depends(get_current_user)):
    """
    Get stream status for camera
    
    GET /api/streams/status/<camera_id>
    Headers: Authorization: Bearer <token>
    """
    try:
        cameras_collection = get_cameras_collection()
        user_id = current_user['user_id']
        
        # Check camera exists and belongs to user
        camera = cameras_collection.find_one({
            '_id': ObjectId(camera_id),
            'user_id': ObjectId(user_id)
        })
        
        if not camera:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Camera not found'
            )
        
        stream_path = camera.get('stream_path')
        if not stream_path:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='Camera stream_path is missing'
            )

        ready = False
        info = None
        try:
            info = _mediamtx.get_path(stream_path)
            if isinstance(info, dict):
                ready = bool(info.get('ready', False))
        except MediaMTXError as e:
            if e.status_code != status.HTTP_404_NOT_FOUND:
                raise HTTPException(status_code=e.status_code, detail=e.detail)

        cameras_collection.update_one(
            {'_id': ObjectId(camera_id)},
            {
                '$set': {
                    'is_streaming': ready
                }
            }
        )

        camera['is_streaming'] = ready

        return {
            'success': True,
            'camera_id': camera_id,
            'is_streaming': ready,
            'mediamtx': info,
            'stream_urls': Camera.get_stream_urls(camera)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get('/active')
async def list_active_streams(current_user: dict = Depends(get_current_user)):
    """
    List all active streams for current user
    
    GET /api/streams/active
    Headers: Authorization: Bearer <token>
    """
    cameras_collection = get_cameras_collection()
    user_id = current_user['user_id']
    
    # Get all user's cameras
    cameras = list(cameras_collection.find({'user_id': ObjectId(user_id)}))
    
    active_streams = []

    for camera in cameras:
        camera_id = str(camera['_id'])
        stream_path = camera.get('stream_path')
        if not stream_path:
            continue

        ready = False
        try:
            info = _mediamtx.get_path(stream_path)
            if isinstance(info, dict):
                ready = bool(info.get('ready', False))
        except MediaMTXError as e:
            if e.status_code != status.HTTP_404_NOT_FOUND:
                continue

        if ready:
            active_streams.append({
                'camera_id': camera_id,
                'camera_name': camera.get('name', ''),
                'stream_path': stream_path,
                'stream_urls': Camera.get_stream_urls(camera)
            })
        else:
            cameras_collection.update_one(
                {'_id': ObjectId(camera_id)},
                {
                    '$set': {
                        'is_streaming': False
                    }
                }
            )
    
    return {
        'success': True,
        'active_streams': active_streams,
        'count': len(active_streams)
    }

# Cleanup on shutdown
def cleanup_all_streams():
    """Stop all active streams on server shutdown"""
    cameras_collection = get_cameras_collection()
    try:
        cameras = list(cameras_collection.find({'is_streaming': True}))
    except Exception:
        cameras = []

    for camera in cameras:
        stream_path = camera.get('stream_path')
        if not stream_path:
            continue
        try:
            _mediamtx.delete_path(stream_path)
        except MediaMTXError:
            pass
        except Exception:
            pass

    try:
        cameras_collection.update_many({'is_streaming': True}, {'$set': {'is_streaming': False}})
    except Exception:
        pass
