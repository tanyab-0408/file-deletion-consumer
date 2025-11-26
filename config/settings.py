import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Deletion Mode
    DELETION_MODE = os.getenv('DELETION_MODE', 'local').lower()
    
    # RabbitMQ
    RABBITMQ_HOST = os.getenv('RABBITMQ_HOST', 'localhost')
    RABBITMQ_PORT = int(os.getenv('RABBITMQ_PORT', 5672))
    RABBITMQ_USER = os.getenv('RABBITMQ_USER')
    RABBITMQ_PASSWORD = os.getenv('RABBITMQ_PASSWORD')
    RABBITMQ_VHOST = os.getenv('RABBITMQ_VHOST', '/')
    RABBITMQ_QUEUE = os.getenv('RABBITMQ_QUEUE')
    
    # Local File System
    LOCAL_BASE_PATH = os.getenv('LOCAL_BASE_PATH', 'C:/SFTP_Root')
    
    # SFTP
    SFTP_HOST = os.getenv('SFTP_HOST')
    SFTP_PORT = int(os.getenv('SFTP_PORT', 22))
    SFTP_USER = os.getenv('SFTP_USER')
    SFTP_PASSWORD = os.getenv('SFTP_PASSWORD')
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = os.getenv('LOG_FILE', 'deletion_service.log')
    
    @classmethod
    def validate(cls):
        """Validate required configuration"""
        # Validate mode
        if cls.DELETION_MODE not in ['local', 'sftp']:
            raise ValueError(f"Invalid DELETION_MODE: {cls.DELETION_MODE}. Must be 'local' or 'sftp'")
        
        # Mode-specific validation
        if cls.DELETION_MODE == 'sftp':
            required = ['SFTP_HOST', 'SFTP_USER', 'SFTP_PASSWORD']
            missing = [key for key in required if not getattr(cls, key)]
            if missing:
                raise ValueError(f"SFTP mode requires: {', '.join(missing)}")
        
        if cls.DELETION_MODE == 'local':
            if not cls.LOCAL_BASE_PATH:
                raise ValueError("LOCAL mode requires LOCAL_BASE_PATH")
        
        # RabbitMQ always required
        required = ['RABBITMQ_USER', 'RABBITMQ_PASSWORD', 'RABBITMQ_QUEUE']
        missing = [key for key in required if not getattr(cls, key)]
        if missing:
            raise ValueError(f"Missing required config: {', '.join(missing)}")
