#!/usr/bin/env python3
"""
Authentication Routes for FastAPI
Endpoints: /api/auth/*
"""

from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, EmailStr
from bson import ObjectId
from utils.db import get_users_collection
from models.user import User
from middleware.auth import create_access_token, get_current_user

router = APIRouter()

# Pydantic models for request/response validation
class RegisterRequest(BaseModel):
    username: str
    email: EmailStr
    password: str

class LoginRequest(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: str
    username: str
    email: str

class AuthResponse(BaseModel):
    success: bool
    message: str
    user: UserResponse
    token: str

@router.post('/register', response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register(data: RegisterRequest):
    """
    Register new user
    
    POST /api/auth/register
    Body: {
        "username": "john_doe",
        "email": "john@example.com",
        "password": "securepassword123"
    }
    """
    # Validate password length
    if len(data.password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Password must be at least 6 characters'
        )
    
    users_collection = get_users_collection()
    
    # Check if username already exists
    if users_collection.find_one({'username': data.username}):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Username already exists'
        )
    
    # Check if email already exists
    if users_collection.find_one({'email': data.email}):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Email already exists'
        )
    
    # Create user
    user_doc = User.create(data.username, data.email, data.password)
    result = users_collection.insert_one(user_doc)
    
    # Create JWT token
    token = create_access_token(result.inserted_id, data.username)
    
    return {
        'success': True,
        'message': 'User registered successfully',
        'user': {
            'id': str(result.inserted_id),
            'username': data.username,
            'email': data.email
        },
        'token': token
    }

@router.post('/login')
async def login(data: LoginRequest):
    """
    User login
    
    POST /api/auth/login
    Body: {
        "username": "john_doe",
        "password": "securepassword123"
    }
    """
    users_collection = get_users_collection()
    
    # Find user
    user_doc = users_collection.find_one({'username': data.username})
    
    if not user_doc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Invalid username or password'
        )
    
    # Verify password
    if not User.verify_password(data.password, user_doc['password_hash']):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Invalid username or password'
        )
    
    # Check if user is active
    if not user_doc.get('is_active', True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='Account is deactivated'
        )
    
    # Create JWT token
    token = create_access_token(user_doc['_id'], data.username)
    
    return {
        'success': True,
        'message': 'Login successful',
        'user': User.to_dict(user_doc),
        'token': token
    }

@router.get('/me')
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """
    Get current user info (protected route)
    
    GET /api/auth/me
    Headers: Authorization: Bearer <token>
    """
    users_collection = get_users_collection()
    
    user_doc = users_collection.find_one({
        '_id': ObjectId(current_user['user_id'])
    })
    
    if not user_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='User not found'
        )
    
    return {
        'success': True,
        'user': User.to_dict(user_doc)
    }
