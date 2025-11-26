import os
from pathlib import Path
from config.settings import Config
from services.file_deleter import FileDeleter
from utils.logger import setup_logger

logger = setup_logger(__name__)

class LocalFileDeleter(FileDeleter):
    """Delete files from local file system"""
    
    def __init__(self):
        self.base_path = Path(Config.LOCAL_BASE_PATH)
    
    def connect(self) -> bool:
        """Validate base path exists"""
        if not self.base_path.exists():
            logger.error(f"Base path does not exist: {self.base_path}")
            return False
        
        logger.info(f"Using local file system: {self.base_path}")
        return True
    
    def disconnect(self):
        """No-op for local file system"""
        logger.info("Local file system - no disconnect needed")
    
    def delete_file(self, filepath: str) -> bool:
        """
        Delete file from local file system
        
        Args:
            filepath: Remote-style path like "/Storepulse3/FWD251114/.../file.dav"
        
        Returns:
            True if deleted successfully
        """
        try:
            # Convert remote path to local path
            relative_path = filepath.lstrip('/')
            full_path = self.base_path / relative_path
            
            logger.info(f"Deleting local file: {full_path}")
            
            if not full_path.exists():
                logger.warning(f"File not found (already deleted?): {full_path}")
                return False  # Change this to False so it's not marked as success
            
            full_path.unlink()
            logger.info(f"Successfully deleted: {full_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete {filepath}: {e}")
            return False

    
    def file_exists(self, filepath: str) -> bool:
        """Check if file exists on local file system"""
        try:
            full_path = Path(filepath)
            return full_path.exists()
        except Exception as e:
            logger.error(f"Error checking file existence: {e}")
            return False
