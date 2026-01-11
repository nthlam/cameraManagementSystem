#!/usr/bin/env python3
"""
User Model - MongoDB Schema
"""

from datetime import datetime
from bson import ObjectId
import bcrypt

class User:
    """User model for authentication"""
    
    @staticmethod
    def create(username, email, password):
        """
        Create new user with hashed password
        
        Args:
            username: Unique username
            email: User email
            password: Plain text password (will be hashed)
            
        Returns:
            dict: User document
        """
        # Hash password với bcrypt
        password_hash = bcrypt.hashpw(
            password.encode('utf-8'),
            bcrypt.gensalt()
        )
        
        return {
            'username': username,
            'email': email,
            'password_hash': password_hash,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow(),
            'is_active': True
        }
    
    @staticmethod
    def verify_password(plain_password, hashed_password):
        """
        Verify password against hash
        
        Args:
            plain_password: Plain text password
            hashed_password: Bcrypt hashed password
            
        Returns:
            bool: True if password matches
        """
        return bcrypt.checkpw(
            plain_password.encode('utf-8'),
            hashed_password
        )
    
    @staticmethod
    def to_dict(user_doc):
        """
        Convert MongoDB document to dict (remove sensitive data)
        
        Args:
            user_doc: MongoDB user document
            
        Returns:
            dict: Safe user data (no password)
        """
        if not user_doc:
            return None
        
        return {
            'id': str(user_doc['_id']),
            'username': user_doc['username'],
            'email': user_doc['email'],
            'is_active': user_doc.get('is_active', True),
            'created_at': user_doc.get('created_at').isoformat() if user_doc.get('created_at') else None
        }
