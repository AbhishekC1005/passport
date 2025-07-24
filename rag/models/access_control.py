"""
Access Control Service for File Permissions
Handles validation of user access to documents based on file metadata.
"""

import logging
from typing import List, Dict, Optional
from pymongo import MongoClient
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

class AccessControlService:
    """Service to handle file access control based on metadata."""
    
    def __init__(self):
        """Initialize the access control service."""
        self.mongo_uri = os.getenv('MONGODB_URI')
        if not self.mongo_uri:
            raise ValueError("MONGODB_URI not found in environment variables")
        
        self.client = MongoClient(self.mongo_uri)
        self.db = self.client.learnrag
        self.file_metadata_collection = self.db.file_metadata
        
        logger.info("Access Control Service initialized")
    
    def get_accessible_files(self, entity_id: str, persona: str) -> List[str]:
        """
        Get list of file paths that the user has access to.
        
        Args:
            entity_id: The user's entity ID
            persona: The user's persona (tenant, landlord, agency, etc.)
            
        Returns:
            List of file paths the user can access
        """
        try:
            # Query for files where user is owner or in entitlements
            query = {
                "$or": [
                    # User is the owner
                    {
                        "owner.persona": persona,
                        "owner.entityId": entity_id
                    },
                    # User is in entitlements
                    {
                        "entitlements": {
                            "$elemMatch": {
                                "persona": persona,
                                "entityId": entity_id
                            }
                        }
                    }
                ],
                "status": "active"  # Only active files
            }
            
            accessible_files = []
            for metadata in self.file_metadata_collection.find(query):
                accessible_files.append(metadata['file_path'])
            
            logger.info(f"Found {len(accessible_files)} accessible files for {persona}:{entity_id}")
            return accessible_files
            
        except Exception as e:
            logger.error(f"Error getting accessible files: {e}")
            return []
    
    def validate_file_access(self, file_path: str, entity_id: str, persona: str) -> bool:
        """
        Validate if a user has access to a specific file.
        
        Args:
            file_path: The S3 file path
            entity_id: The user's entity ID
            persona: The user's persona
            
        Returns:
            True if user has access, False otherwise
        """
        try:
            query = {
                "file_path": file_path,
                "status": "active",
                "$or": [
                    # User is the owner
                    {
                        "owner.persona": persona,
                        "owner.entityId": entity_id
                    },
                    # User is in entitlements
                    {
                        "entitlements": {
                            "$elemMatch": {
                                "persona": persona,
                                "entityId": entity_id
                            }
                        }
                    }
                ]
            }
            
            metadata = self.file_metadata_collection.find_one(query)
            has_access = metadata is not None
            
            logger.info(f"Access validation for {file_path}: {persona}:{entity_id} -> {'Granted' if has_access else 'Denied'}")
            return has_access
            
        except Exception as e:
            logger.error(f"Error validating file access: {e}")
            return False
    
    def get_file_metadata(self, file_path: str) -> Optional[Dict]:
        """
        Get metadata for a specific file.
        
        Args:
            file_path: The S3 file path
            
        Returns:
            File metadata dictionary or None if not found
        """
        try:
            metadata = self.file_metadata_collection.find_one({"file_path": file_path})
            return metadata
        except Exception as e:
            logger.error(f"Error getting file metadata: {e}")
            return None
    
    def get_all_file_metadata(self) -> List[Dict]:
        """
        Get metadata for all files.
        
        Returns:
            List of all file metadata dictionaries
        """
        try:
            metadata_list = list(self.file_metadata_collection.find({}))
            logger.info(f"📋 Retrieved metadata for {len(metadata_list)} files")
            return metadata_list
        except Exception as e:
            logger.error(f"Error getting all file metadata: {e}")
            return []
    
    def close(self):
        """Close the MongoDB connection."""
        if hasattr(self, 'client'):
            self.client.close()
            logger.info("Access Control Service connection closed") 