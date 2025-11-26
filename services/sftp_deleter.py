
import paramiko
from config.settings import Config
from services.file_deleter import FileDeleter
from utils.logger import setup_logger

logger = setup_logger(__name__)

class SFTPFileDeleter(FileDeleter):
    """Delete files from SFTP server"""
    
    def __init__(self):
        self.client = None
        self.sftp = None
    
    def connect(self) -> bool:
        """Connect to SFTP server"""
        try:
            self.client = paramiko.SSHClient()
            self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            self.client.connect(
                hostname=Config.SFTP_HOST,
                port=Config.SFTP_PORT,
                username=Config.SFTP_USER,
                password=Config.SFTP_PASSWORD
            )
            
            self.sftp = self.client.open_sftp()
            logger.info(f"Connected to SFTP: {Config.SFTP_HOST}:{Config.SFTP_PORT}")
            return True
            
        except Exception as e:
            logger.error(f"SFTP connection failed: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from SFTP server"""
        if self.sftp:
            self.sftp.close()
        if self.client:
            self.client.close()
        logger.info("Disconnected from SFTP")
    
    def delete_file(self, filepath: str) -> bool:
        """Delete file from SFTP server"""
        try:
            if not self.sftp:
                if not self.connect():
                    return False
            
            self.sftp.remove(filepath)
            logger.info(f"✓ Deleted file: {filepath}")
            return True
            
        except FileNotFoundError:
            logger.warning(f"File not found (already deleted?): {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete {filepath}: {e}")
            return False
    
    def file_exists(self, filepath: str) -> bool:
        """Check if file exists on SFTP server"""
        try:
            self.sftp.stat(filepath)
            return True
        except FileNotFoundError:
            return False
        except Exception as e:
            logger.error(f"Error checking file existence: {e}")
            return False
