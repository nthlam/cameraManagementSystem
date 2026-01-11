#!/usr/bin/env python3
"""
Camera Management Routes for FastAPI
Endpoints: /api/cameras/*
"""

from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
from typing import Optional
import re
from bson import ObjectId
from utils.db import get_cameras_collection
from models.camera import Camera
from middleware.auth import get_current_user

router = APIRouter()

def _slugify(value: str) -> str:
    value = (value or '').strip().lower()
    value = re.sub(r'[^a-z0-9]+', '-', value)
    value = re.sub(r'-{2,}', '-', value).strip('-')
    return value or 'camera'

# Pydantic models
class CameraCreate(BaseModel):
    name: str
    rtsp_url: str
    description: Optional[str] = ""
    location: Optional[str] = ""

class CameraUpdate(BaseModel):
    name: Optional[str] = None
    rtsp_url: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None

@router.get('')
async def list_cameras(current_user: dict = Depends(get_current_user)):
    """
    Get all cameras for current user
    
    GET /api/cameras
    Headers: Authorization: Bearer <token>
    """
    cameras_collection = get_cameras_collection()
    user_id = current_user['user_id']
    
    cameras = list(cameras_collection.find({'user_id': ObjectId(user_id)}))
    
    return {
        'success': True,
        'cameras': [Camera.to_dict(cam) for cam in cameras]
    }

@router.post('', status_code=status.HTTP_201_CREATED)
async def add_camera(data: CameraCreate, current_user: dict = Depends(get_current_user)):
    """
    Add new camera
    
    POST /api/cameras
    Headers: Authorization: Bearer <token>
    Body: {
        "name": "Entrance Camera",
        "rtsp_url": "rtsp://192.168.1.100:554/stream1",
        "description": "Main entrance surveillance",
        "location": "Front door"
    }
    """
    try:
        user_id = current_user['user_id']
        cameras_collection = get_cameras_collection()
        
        # Check for duplicate camera name
        existing = cameras_collection.find_one({
            'user_id': ObjectId(user_id),
            'name': data.name
        })
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail='Camera with this name already exists'
            )
        
        camera_id = ObjectId()
        stream_path = f"{_slugify(data.name)}-{str(camera_id)}"

        # Create camera
        camera_doc = Camera.create(
            user_id=user_id,
            name=data.name,
            rtsp_url=data.rtsp_url,
            description=data.description,
            location=data.location,
            _id=camera_id,
            stream_path=stream_path
        )
        
        result = cameras_collection.insert_one(camera_doc)
        
        # Fetch created camera
        created_camera = cameras_collection.find_one({'_id': result.inserted_id})
        
        return {
            'success': True,
            'message': 'Camera added successfully',
            'camera': Camera.to_dict(created_camera)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )

@router.get('/{camera_id}')
async def get_camera(camera_id: str, current_user: dict = Depends(get_current_user)):
    """
    Get camera details
    
    GET /api/cameras/<camera_id>
    Headers: Authorization: Bearer <token>
    """
    try:
        cameras_collection = get_cameras_collection()
        user_id = current_user['user_id']
        
        camera = cameras_collection.find_one({
            '_id': ObjectId(camera_id),
            'user_id': ObjectId(user_id)
        })
        
        if not camera:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Camera not found'
            )
        
        return {
            'success': True,
            'camera': Camera.to_dict(camera)
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Invalid camera ID'
        )

@router.put('/{camera_id}')
async def update_camera(camera_id: str, data: CameraUpdate, current_user: dict = Depends(get_current_user)):
    """
    Update camera
    
    PUT /api/cameras/<camera_id>
    Headers: Authorization: Bearer <token>
    Body: {
        "name": "New Name",
        "rtsp_url": "rtsp://192.168.1.100:554/stream1",
        "description": "Updated description",
        "location": "New location"
    }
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
        
        # Prepare update data (exclude None values)
        update_data = data.model_dump(exclude_unset=True)
        
        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='No fields to update'
            )
        
        # Update camera
        result = Camera.update(cameras_collection, camera_id, update_data)
        
        if result.matched_count == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Camera not found'
            )
        
        # Fetch updated camera
        updated_camera = cameras_collection.find_one({'_id': ObjectId(camera_id)})
        
        return {
            'success': True,
            'message': 'Camera updated successfully',
            'camera': Camera.to_dict(updated_camera)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.delete('/{camera_id}')
async def delete_camera(camera_id: str, current_user: dict = Depends(get_current_user)):
    """
    Delete camera
    
    DELETE /api/cameras/<camera_id>
    Headers: Authorization: Bearer <token>
    """
    try:
        cameras_collection = get_cameras_collection()
        user_id = current_user['user_id']
        
        result = cameras_collection.delete_one({
            '_id': ObjectId(camera_id),
            'user_id': ObjectId(user_id)
        })
        
        if result.deleted_count == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Camera not found'
            )
        
        return {
            'success': True,
            'message': 'Camera deleted successfully'
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Invalid camera ID'
        )

@router.get('/{camera_id}/stream-url')
async def get_stream_url(camera_id: str, current_user: dict = Depends(get_current_user)):
    """
    Get MediaMTX stream URLs for camera
    
    GET /api/cameras/<camera_id>/stream-url
    Headers: Authorization: Bearer <token>
    
    Returns URLs for WebRTC, HLS, and RTSP streams
    """
    try:
        cameras_collection = get_cameras_collection()
        user_id = current_user['user_id']
        
        camera = cameras_collection.find_one({
            '_id': ObjectId(camera_id),
            'user_id': ObjectId(user_id)
        })
        
        if not camera:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail='Camera not found'
            )
        
        # Get stream URLs from camera
        stream_urls = Camera.get_stream_urls(camera)
        
        return {
            'success': True,
            'stream_urls': stream_urls
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
