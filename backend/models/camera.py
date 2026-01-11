#!/usr/bin/env python3
"""
Camera Model - MongoDB Schema
"""

from datetime import datetime
import os
from bson import ObjectId

class Camera:
    """Camera model"""
    
    @staticmethod
    def create(user_id, name, rtsp_url, description="", location="", **kwargs):
        """
        Create new camera document
        
        Args:
            user_id: Owner user ID (ObjectId)
            name: Camera name
            rtsp_url: RTSP input URL
            description: Camera description
            location: Camera location
            **kwargs: Additional fields (stream_path, type)
            
        Returns:
            dict: Camera document
        """
        stream_path = kwargs.get('stream_path')
        if not stream_path:
            stream_path = f"cam_{ObjectId()}"

        camera_doc = {
            'user_id': ObjectId(user_id) if isinstance(user_id, str) else user_id,
            'name': name,
            'rtsp_url': rtsp_url,
            'description': description,
            'location': location,
            'stream_path': stream_path,
            'type': kwargs.get('type', 'rtsp'),
            'is_streaming': False,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }

        _id = kwargs.get('_id')
        if _id is not None:
            camera_doc['_id'] = _id

        return camera_doc
    
    @staticmethod
    def to_dict(camera_doc, include_password=False):
        """
        Convert MongoDB document to dict
        
        Args:
            camera_doc: MongoDB camera document
            include_password: Whether to include RTSP password
            
        Returns:
            dict: Camera data
        """
        if not camera_doc:
            return None
        
        data = {
            'id': str(camera_doc['_id']),
            'user_id': str(camera_doc['user_id']),
            'name': camera_doc['name'],
            'rtsp_url': camera_doc.get('rtsp_url', ''),
            'description': camera_doc.get('description', ''),
            'location': camera_doc.get('location', ''),
            'stream_path': camera_doc.get('stream_path', ''),
            'type': camera_doc.get('type', 'rtsp'),
            'is_streaming': camera_doc.get('is_streaming', False),
            'created_at': camera_doc.get('created_at').isoformat() if camera_doc.get('created_at') else None,
            'updated_at': camera_doc.get('updated_at').isoformat() if camera_doc.get('updated_at') else None
        }
        
        if include_password:
            data['password'] = camera_doc.get('password', '')
        
        return data

    @staticmethod
    def update(cameras_collection, camera_id: str, update_data: dict):
        """Update camera document by id"""
        update_data = dict(update_data or {})
        update_data['updated_at'] = datetime.utcnow()
        return cameras_collection.update_one(
            {'_id': ObjectId(camera_id)},
            {'$set': update_data}
        )

    @staticmethod
    def get_stream_urls(camera_doc: dict) -> dict:
        """Build MediaMTX stream URLs for a camera"""
        public_ip = os.getenv('PUBLIC_IP') or 'localhost'
        rtsp_port = int(os.getenv('MEDIAMTX_RTSP_PORT', 8554))
        webrtc_port = int(os.getenv('MEDIAMTX_WEBRTC_PORT', 8889))
        hls_port = int(os.getenv('MEDIAMTX_HLS_PORT', 8888))

        stream_path = camera_doc.get('stream_path', '')
        return {
            'rtsp': f"rtsp://{public_ip}:{rtsp_port}/{stream_path}",
            'webrtc': f"http://{public_ip}:{webrtc_port}/{stream_path}/whep",
            'webrtc_page': f"http://{public_ip}:{webrtc_port}/#{stream_path}",
            'hls': f"http://{public_ip}:{hls_port}/{stream_path}/index.m3u8"
        }
