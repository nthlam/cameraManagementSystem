#!/usr/bin/env python3
"""
MongoDB Atlas Database Connection
"""

import os
from pymongo import MongoClient
from pymongo.server_api import ServerApi
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# MongoDB Configuration
MONGODB_URI = os.getenv('MONGODB_URI')
MONGODB_DB_NAME = os.getenv('MONGODB_DB_NAME', 'surveillance_system')

# Global database instance
_db_client = None
_database = None

def get_db():
    return get_database()

def test_connection():
    try:
        get_database().command('ping')
        return True
    except Exception:
        return False

def get_database():
    """
    Get MongoDB database instance (singleton pattern)
    Returns: MongoDB database object
    """
    global _db_client, _database
    
    if _database is None:
        try:
            # Create MongoDB client
            _db_client = MongoClient(
                MONGODB_URI,
                server_api=ServerApi('1'),
                maxPoolSize=50,
                minPoolSize=10,
                serverSelectionTimeoutMS=5000
            )
            
            # Test connection
            _db_client.admin.command('ping')
            print(f"✅ Successfully connected to MongoDB Atlas!")
            
            # Get database
            _database = _db_client[MONGODB_DB_NAME]
            
            # Create indexes
            _create_indexes()
            
        except Exception as e:
            print(f"❌ Failed to connect to MongoDB: {e}")
            raise
    
    return _database

def _create_indexes():
    """Create database indexes for better performance"""
    try:
        db = _database
        
        # Users collection indexes
        db.users.create_index('username', unique=True)
        db.users.create_index('email', unique=True)
        
        # Cameras collection indexes
        db.cameras.create_index('user_id')
        db.cameras.create_index([('user_id', 1), ('name', 1)])
        
        print("✅ Database indexes created successfully")
        
    except Exception as e:
        print(f"⚠️  Warning: Failed to create indexes: {e}")

def close_database():
    """Close MongoDB connection"""
    global _db_client
    if _db_client:
        _db_client.close()
        print("MongoDB connection closed")

# Collections helper
def get_users_collection():
    """Get users collection"""
    return get_database().users

def get_cameras_collection():
    """Get cameras collection"""
    return get_database().cameras
