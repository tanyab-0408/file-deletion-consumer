from config.settings import Config
from services.file_deleter import FileDeleter
from services.local_deleter import LocalFileDeleter
from services.sftp_deleter import SFTPFileDeleter
from utils.logger import setup_logger

logger = setup_logger(__name__)

class DeleterFactory:
    """Factory to create appropriate file deleter based on mode"""
    
    @staticmethod
    def create() -> FileDeleter:
        """
        Create file deleter based on DELETION_MODE config
        
        Returns:
            FileDeleter instance (LocalFileDeleter or SFTPFileDeleter)
        """
        mode = Config.DELETION_MODE
        
        if mode == 'local':
            logger.info("Using LOCAL file deletion mode")
            return LocalFileDeleter()
        elif mode == 'sftp':
            logger.info("Using SFTP file deletion mode")
            return SFTPFileDeleter()
        else:
            raise ValueError(f"Invalid deletion mode: {mode}")
